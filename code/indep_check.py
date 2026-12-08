"""Independent exact-rational check of the two-store capacity theorem.

Implements, in exact rational arithmetic,
  * the original fleet's hindsight optimum, as an exactly certified LP (certlp.py),
  * the zero-preview controller at epsilon* = min(a,H):
      - H <= a: proportional virtual scalar battery, greedy;
      - H >  a: frontier recursion (c,U,V,S) + emulator with capacities (2a,b),
        run causally: plans to the next possible breakpoint of the hypothetical
        constant-input bounds (capped by a fixed maximum), interrupted when the
        real input changes (the controller never sees the change time).
Every check is exact (Fractions).  Fails loudly with SystemExit (not assert).
"""
from fractions import Fraction as F
import itertools, json, random, sys
from certlp import CertLP as LP


def fail(msg):
    raise SystemExit("CHECK FAILED: " + msg)


def oracle(fleet, trace, eta=F(1)):
    """Exact hindsight minimum UE of fleet on trace=[(r,h)], physical bus signs."""
    caps, pw, beta = fleet
    lp = LP()
    s = [None, None]
    obj = {}
    const = F(0)
    for (r, h) in trace:
        ns = [lp.var(ub=caps[i]) for i in range(2)]
        c = [lp.var(ub=beta * pw[i] * h) for i in range(2)]
        d = [lp.var(ub=pw[i] * h) for i in range(2)]
        for i in range(2):
            row = {ns[i]: 1, c[i]: -1, d[i]: 1}
            rhs = F(0)
            if s[i] is None:
                rhs = caps[i]
            else:
                row[s[i]] = -1
            lp.add(row, '==', rhs)
        net = {d[0]: 1, d[1]: 1, c[0]: -1 / eta, c[1]: -1 / eta}  # net delivered to bus
        if r < 0:
            D = -r * h
            lp.add(net, '>=', 0)
            lp.add(net, '<=', D)
            for k, v in net.items():
                obj[k] = obj.get(k, 0) - v
            const += D
        elif r > 0:
            R = r * h
            lp.add(net, '<=', 0)
            lp.add(net, '>=', -R)
        else:
            lp.add(net, '==', 0)
        s = ns
    st, val, low = lp.solve(obj)
    if st != 'optimal':
        fail("oracle LP not exactly certified: " + st)
    return val + const


class Frontier:
    def __init__(self, a, b, p, q, beta):
        self.a, self.b, self.p, self.q, self.beta = a, b, p, q, beta
        self.P = p + q
        self.C = a + b
        self.c, self.U, self.V, self.S = F(0), a, b, a + b

    def step(self, r, h):
        a, b, p, q, be, P, C = self.a, self.b, self.p, self.q, self.beta, self.P, self.C
        c, U, V, S = self.c, self.U, self.V, self.S
        if r < 0:
            D = -r * h
            d = min(D, P * h, S, U + q * h, V + p * h)
            S2 = S - d
            U2 = min(a, U + be * p * h, U + q * h - d, S2)
            V2 = min(b, V + be * q * h, V + p * h - d, S2)
            return (c + D - d, U2, V2, S2, -d)
        R = r * h
        g = min(R, be * P * h, a + V + be * q * h - S, b + U + be * p * h - S, C - S)
        S2 = S + g
        U2 = min(a, U + be * p * h, U + q * h + g, S2)
        V2 = min(b, V + be * q * h, V + p * h + g, S2)
        return (c, U2, V2, S2, g)

    def atoms(self, r):
        """Affine functions (const, slope) of h whose pairwise crossings contain
        every breakpoint of l(h), m(h), S(h), d(h) or g(h) under constant input r."""
        a, b, p, q, be, P, C = self.a, self.b, self.p, self.q, self.beta, self.P, self.C
        U, V, S = self.U, self.V, self.S
        th = p / P
        out = []
        if r < 0:
            dat = [(F(0), -r), (F(0), P), (S, F(0)), (U, q), (V, p)]
            out += dat
            for (d0, d1) in dat:
                Ua = [(a, F(0)), (U, be * p), (U - d0, q - d1), (S - d0, -d1)]
                Va = [(b, F(0)), (V, be * q), (V - d0, p - d1), (S - d0, -d1)]
                out += Ua + Va + [(th * (S - d0), -th * d1), ((1 - th) * (S - d0), -(1 - th) * d1)]
                out += [(v0 - a, v1) for (v0, v1) in Va] + [(S - d0, -d1)]
        else:
            gat = [(F(0), r), (F(0), be * P), (a + V - S, be * q), (b + U - S, be * p), (C - S, F(0))]
            out += gat
            for (g0, g1) in gat:
                Ua = [(a, F(0)), (U, be * p), (U + g0, q + g1), (S + g0, g1)]
                Va = [(b, F(0)), (V, be * q), (V + g0, p + g1), (S + g0, g1)]
                out += Ua + Va + [(th * (S + g0), th * g1), ((1 - th) * (S + g0), (1 - th) * g1)]
                out += [(v0 - a, v1) for (v0, v1) in Va] + [(S + g0, g1)]
        out.append((F(0), F(0)))
        return out

    def vec(self, r, h):
        c2, U2, V2, S2, inc = self.step(r, h)
        l2, m2 = lm(self, U2, V2, S2)
        return (c2, U2, V2, S2, inc, l2, m2)

    def next_breakpoint(self, r, cap):
        """First genuine slope change (in h) of (c,U,V,S,service,l,m) under
        constant input r, searched among all atom crossings (a superset of the
        breakpoints); None if there is none before cap."""
        at = self.atoms(r)
        cands = set()
        for (c1, s1), (c2, s2) in itertools.combinations(at, 2):
            if s1 != s2:
                t = (c2 - c1) / (s1 - s2)
                if 0 < t < cap:
                    cands.add(t)
        pts = [F(0)] + sorted(cands) + [cap]
        vals = [self.vec(r, t) for t in pts]
        prev = None
        for i in range(1, len(pts)):
            slope = tuple((vals[i][k] - vals[i - 1][k]) / (pts[i] - pts[i - 1]) for k in range(7))
            if prev is not None and slope != prev:
                return pts[i - 1]
            prev = slope
        return None


def lm(fr, U, V, S):
    th = fr.p / fr.P
    return min(U, th * S), max(min(V, (1 - th) * S), V - fr.a, F(0))


def emulator_endpoint(fr, x, y, r, h):
    a, b, p, q, be = fr.a, fr.b, fr.p, fr.q, fr.beta
    c2, U2, V2, S2, inc = fr.step(r, h)
    l2, m2 = lm(fr, U2, V2, S2)
    L1, H1 = max(F(0), x - p * h, l2), min(2 * a, x + be * p * h)
    L2, H2 = max(F(0), y - q * h, m2), min(b, y + be * q * h)
    if L1 > H1 or L2 > H2:
        fail("empty interval")
    if r < 0:
        T = x + y + inc  # inc = -d
    elif r > 0:
        T = min(H1 + H2, x + y + r * h)
    else:
        T = x + y
    lo, hi = max(L1, T - H2), min(H1, T - L2)
    if lo > hi:
        fail("empty projection interval")
    x2 = min(max(x, lo), hi)
    return x2, T - x2, (c2, U2, V2, S2, inc)


def run_frontier_controller(a, b, p, q, beta, trace, delta_max, rng, record):
    """Causal run; returns list of checkpoints (prefix_trace, candidate_UE)."""
    fr = Frontier(a, b, p, q, beta)
    x, y = 2 * a, b
    ue = F(0)
    checkpoints = []
    prefix = []
    for (r, h) in trace:
        rem = h
        seg_used = F(0)
        while rem > 0:
            bp = fr.next_breakpoint(r, delta_max)
            L = delta_max if bp is None else bp
            x2, y2, st = emulator_endpoint(fr, x, y, r, L)
            if rem >= L:
                tau = L
                nx, ny = x2, y2
            else:
                tau = rem
                al = rem / L
                nx, ny = x + al * (x2 - x), y + al * (y2 - y)
            # true frontier over the elapsed time tau
            c2, U2, V2, S2, inc = fr.step(r, tau)
            # physical checks: power and capacity, bus sign
            dx, dy = nx - x, ny - y
            if not (-p * tau <= dx <= beta * p * tau and -q * tau <= dy <= beta * q * tau):
                fail("power bound")
            if not (0 <= nx <= 2 * a and 0 <= ny <= b):
                fail("capacity")
            net = dx + dy
            if r < 0:
                D = -r * tau
                if not (-D <= net <= 0):
                    fail("deficit bus sign")
                ue += D + net
            elif r > 0:
                if not (0 <= net <= r * tau):
                    fail("surplus bus sign")
            else:
                if net != 0:
                    fail("idle bus")
            fr.c, fr.U, fr.V, fr.S = c2, U2, V2, S2
            l2, m2 = lm(fr, U2, V2, S2)
            if not (nx >= l2 and ny >= m2 and nx + ny >= S2):
                fail("invariant")
            if ue != fr.c:
                fail("candidate UE != frontier cost")
            x, y = nx, ny
            rem -= tau
            seg_used += tau
            record['actions'] += 1
            if rem > 0 and rng.random() < 0.25:
                checkpoints.append((prefix + [(r, seg_used)], ue))
        prefix.append((r, h))
        checkpoints.append((list(prefix), ue))
    return checkpoints


def run_proportional(a, b, p, q, beta, trace, record):
    P = p + q; C = a + b; tau = C / P
    Y = C; ue = F(0); cps = []; prefix = []
    for (r, h) in trace:
        if r < 0:
            dlv = min(-r * h, P * h, Y); Y -= dlv; ue += -r * h - dlv
        elif r > 0:
            Y += min(r * h, beta * P * h, C - Y)
        x = p / P * Y; y = q / P * Y + (b - q * tau)
        if not (0 <= x <= p * tau and 0 <= y <= b):
            fail("proportional capacity")
        prefix.append((r, h)); cps.append((list(prefix), ue))
        record['actions'] += 1
    return cps


def rand_q(rng, lo, hi, den):
    return F(rng.randint(lo * den, hi * den), den)


def main(n_instances=120, seed=20261208):
    rng = random.Random(seed)
    rec = {'instances': 0, 'wide_instances': 0, 'proportional_instances': 0,
           'lp_comparisons': 0, 'actions': 0, 'max_beta': 0, 'min_beta': 99,
           'max_duration_ratio': 0, 'strictly_better_than_oracle': 0}
    for it in range(n_instances):
        a = rand_q(rng, 1, 3, 2); p = rand_q(rng, 1, 3, 2); q = rand_q(rng, 1, 3, 2)
        beta = rng.choice([F(1, 3), F(1, 2), F(1), F(2), F(3)])
        wide = it % 2 == 0
        # long store: duration ratio chosen so that H > a (wide) or H <= a
        P = p + q
        if wide:
            # H = (pb - qa)/P > a  <=>  b > a(P+q)/p
            b = a * (P + q) / p + rand_q(rng, 1, 12, 2)
        else:
            lo = a * q / p; hi = a * (P + q) / p
            b = lo + (hi - lo) * F(rng.randint(0, 8), 8)
        H = (p * b - q * a) / P
        ntr = rng.randint(2, 6)
        trace = []
        for _ in range(ntr):
            kind = rng.random()
            if kind < 0.45:
                r = -rand_q(rng, 0, 4, 2) * P / 2 - F(1, 4)
            elif kind < 0.85:
                r = rand_q(rng, 1, 4, 2) * beta * P / 2
            else:
                r = F(0)
            h = rand_q(rng, 1, 8, 4)
            trace.append((r, h))
        if H > a:
            cps = run_frontier_controller(a, b, p, q, beta, trace, F(rng.randint(1, 4), 2), rng, rec)
            rec['wide_instances'] += 1
        else:
            cps = run_proportional(a, b, p, q, beta, trace, rec)
            rec['proportional_instances'] += 1
        for pre, ue in cps:
            opt = oracle(((a, b), (p, q), beta), pre)
            rec['lp_comparisons'] += 1
            if ue > opt:
                fail(f"candidate UE {ue} > oracle {opt} on {pre} params {(a,b,p,q,beta)}")
            if H > a and ue != opt:
                fail("frontier cost differs from exact LP optimum")
            if ue < opt:
                rec['strictly_better_than_oracle'] += 1
        rec['instances'] += 1
        rec['max_beta'] = max(rec['max_beta'], float(beta)); rec['min_beta'] = min(rec['min_beta'], float(beta))
        rec['max_duration_ratio'] = max(rec['max_duration_ratio'], float((b / q) / (a / p)))
    return rec


if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 120
    out = main(n)
    out['status'] = 'all exact checks passed'
    print(json.dumps(out, indent=1))

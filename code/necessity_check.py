"""Exact check of the necessity construction just below epsilon*.

For each parameter set, take eps = target < epsilon*, build the paper's finite
family (common prefix, optional neutral pairs hiding the fork beyond a
perfect preview of length ell, fork A/B, padding, exact-energy reset,
m episodes, all 2^m words) and solve, on the scenario tree, the minimum
short-store addition for which a non-anticipative controller with preview
ell has zero UE at every node (the original hindsight optimum is zero at
every node, which is also certified by LP).  The tree controller knows the
whole family and all segment lengths, so this minimum is a LOWER bound for
any causal controller.  An exact rational dual bound > target confirms failure.
"""
from fractions import Fraction as F
import json, sys
from certlp import CertLP


def fail(msg):
    raise SystemExit("CHECK FAILED: " + msg)


def edge(lp, prev, caps, pw, beta, r, h, eps=None):
    ns = []; net = {}
    for i in range(2):
        if eps is not None and i == 0:
            s = lp.var(); lp.add({s: 1, eps: -1}, '<=', caps[0])
        else:
            s = lp.var(ub=caps[i])
        c = lp.var(ub=beta * pw[i] * h); d = lp.var(ub=pw[i] * h)
        if isinstance(prev[i], tuple):
            lp.add({s: 1, c: -1, d: 1, prev[i][1]: -1}, '==', prev[i][0])
        else:
            lp.add({s: 1, prev[i]: -1, c: -1, d: 1}, '==', 0)
        net[d] = net.get(d, 0) + 1; net[c] = net.get(c, 0) - 1
        ns.append(s)
    if r < 0:
        lp.add(net, '>=', 0); lp.add(net, '<=', -r * h)
        return ns, {k: -v for k, v in net.items()}, -r * h
    if r > 0:
        lp.add(net, '<=', 0); lp.add(net, '>=', -r * h)
    else:
        lp.add(net, '==', 0)
    return ns, {}, F(0)


def oracle_value(caps, pw, beta, path):
    lp = CertLP(); st = [(caps[0], None), (caps[1], None)]
    # fixed start via constant offsets
    s0 = [lp.var(ub=caps[0]), lp.var(ub=caps[1])]
    lp.add({s0[0]: 1}, '==', caps[0]); lp.add({s0[1]: 1}, '==', caps[1])
    st = s0; obj = {}; const = F(0)
    for (r, h) in path:
        st, ue, k = edge(lp, st, caps, pw, beta, r, h)
        for j, v in ue.items():
            obj[j] = obj.get(j, 0) + v
        const += k
    status, val, low = lp.solve(obj)
    if status != 'optimal':
        fail('oracle not certified')
    return val + const


def split(segs, t):
    """split segment list at elapsed time t -> (before, after)"""
    before = []; after = []; acc = F(0)
    for (r, h) in segs:
        if acc + h <= t:
            before.append((r, h))
        elif acc >= t:
            after.append((r, h))
        else:
            before.append((r, t - acc)); after.append((r, acc + h - t))
        acc += h
    return before, after


def family_tree(a, b, p, q, beta, eps, ell, m):
    P = p + q; C = a + b; t0 = a / p; Dl = b / q - a / p; H = (p * b - q * a) / P
    tc = eps / p + (min(t0, H / p) - eps / p) * F(9, 10)   # strictly inside the allowed interval
    k = p * tc - eps
    delta = (t0 - tc) / 2
    N = 0
    if ell > 0:
        N = int(ell / (delta * (1 + 1 / beta))) + 1
    neutral = []
    for _ in range(N):
        neutral += [(-P, delta), (beta * P, delta / beta)]
    TB = t0 + P * tc / q
    A = [(-P, t0)]
    Bb = [(beta * P, tc / beta), (-(q + a / TB), TB)]
    la = sum(h for _, h in A); lb = sum(h for _, h in Bb)
    if lb > la: A = A + [(F(0), lb - la)]
    if la > lb: Bb = Bb + [(F(0), la - lb)]
    reset = [(C / ((b / q) / beta), (b / q) / beta)]
    common = [(-q, Dl)] + neutral
    tot = sum(h for _, h in common)
    reveal = max(F(0), tot - ell)
    shared, hidden_tail = split(common, reveal)
    # tree as nodes: id -> (parent, r, h)
    nodes = {0: (None, None, None)}
    def chain(par, segs):
        for (r, h) in segs:
            if h > 0:
                nid = len(nodes); nodes[nid] = (par, r, h); par = nid
        return par
    front = [0]
    for e in range(m):
        new = []
        for n in front:
            x = chain(n, shared)
            for br in (A, Bb):
                y = chain(x, hidden_tail + br + (reset if e < m - 1 else []))
                new.append(y)
        front = new
    return nodes, {'t_c': tc, 'k': k, 'N_neutral': N, 'leaves': len(front)}


def min_eps_tree(a, b, p, q, beta, nodes):
    caps = (a, b); pw = (p, q)
    lp = CertLP(); e = lp.var()
    s1 = lp.var(); s2 = lp.var(ub=b)
    lp.add({s1: 1, e: -1}, '==', a); lp.add({s2: 1}, '==', b)
    state = {0: ([s1, s2], {}, F(0))}
    paths = {0: []}
    for n in sorted(nodes):
        if n == 0: continue
        par, r, h = nodes[n]
        paths[n] = paths[par] + [(r, h)]
        pst, pue, pk = state[par]
        ns, ue, k = edge(lp, pst, caps, pw, beta, r, h, eps=e)
        tot = dict(pue)
        for j, v in ue.items(): tot[j] = tot.get(j, 0) + v
        state[n] = (ns, tot, pk + k)
        orc = oracle_value(caps, pw, beta, paths[n]) if n % 7 == 0 or r < 0 else None
        if orc is not None and orc != 0:
            fail('original oracle not zero on family')
        if tot:
            lp.add(tot, '<=', -(pk + k))          # candidate UE <= 0 = oracle
    status, val, low = lp.solve({e: 1})
    if status == 'infeasible':
        return None, None
    return val, low


def main():
    out = []
    cases = [
        # a, b, p, q, beta, ell
        (F(1), F(10), F(1), F(1), F(1), F(0), F(7, 8)),
        (F(1), F(10), F(1), F(1), F(1), F(3)),
        (F(2), F(24), F(1), F(2), F(1), F(0)),
        (F(2), F(24), F(1), F(2), F(1, 2), F(2)),
        (F(1), F(2), F(1), F(1), F(1), F(0)),       # H = 1/2 < a
        (F(1), F(2), F(1), F(1), F(2), F(1)),
        (F(3, 2), F(5), F(2), F(1), F(1), F(0)),
    ]
    for case in cases:
        a, b, p, q, beta, ell = case[:6]
        frac = case[6] if len(case) > 6 else F(3, 4)
        H = (p * b - q * a) / (p + q); es = min(a, H)
        target = es * frac
        nodes, info = None, None
        m = 1
        while True:
            nodes, info = family_tree(a, b, p, q, beta, target, ell, m)
            if m * info['k'] > target:
                break
            m += 1
        val, low = min_eps_tree(a, b, p, q, beta, nodes)
        ok = low is not None and low > target
        rec = {'a': str(a), 'b': str(b), 'p': str(p), 'q': str(q), 'beta': str(beta), 'preview': str(ell),
               'epsilon_star': str(es), 'tested_eps': str(target), 'episodes': m,
               'leaves': info['leaves'], 'neutral_pairs': info['N_neutral'],
               'tree_min_eps_upper': str(val), 'tree_min_eps_exact_lower_bound': str(low),
               'failure_confirmed': ok}
        out.append(rec)
        print(json.dumps(rec), flush=True)
        if not ok:
            fail('necessity not confirmed for ' + str(rec))
    return out


if __name__ == '__main__':
    res = main()
    print(json.dumps({'status': 'all necessity checks confirmed', 'cases': len(res)}))

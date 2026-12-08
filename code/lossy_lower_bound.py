"""Lossy wide-duration lower bound: exact scenario-tree certificate.

Three-word episode (zero preview), all stores start full, common efficiency eta:
  prefix  slow demand rho=min(p,q) for (C-S)/rho: original min-cost states have
          total S and every short level in [0,a]  (needs a <= C-S, i.e. S <= b);
  B       saturated charging (usable beta*P, external beta*P/eta) for a/(beta p);
          original at (0,S) absorbs a + q a/p (needs b-S >= q a/p);
  R       full-power demand P for a/p, idle T=max(a/(eta q), a/(beta p));
          then  A: full-power demand for a/p (original transferred a usable),
                C: nothing further;
  each word then drains exactly the original fleet's remaining energy at rate rho,
  is padded with idle to a common episode length, and (except in the last
  episode) receives an exact reset of C usable energy.
Original hindsight UE is zero on every word (explicit schedules; also LP-checked).
The candidate (capacities (a+eps,b)) on the tree may use the whole tree, so the
minimum eps is a LOWER bound for every causal (even randomised) policy.
Prediction from the energy argument: eps_m = 2a m(1-eta)/(1+m(1-eta)).
"""
from fractions import Fraction as F
import json, sys
from certlp import CertLP


def words(a, b, p, q, beta, eta, S, u=None, v=None):
    u = a if u is None else u
    v = a if v is None else v
    P = p + q; C = a + b; rho = min(p, q)
    pre = [(-rho, (C - S) / rho)]
    Tidle = max(u / (eta * q), u / (beta * p))
    B = [(beta * P / eta, v / (beta * p))]
    totB = S + v + q * v / p                       # original at (a-v, S-a+v)
    R = [(-P, u / p), (F(0), Tidle)]
    A = R + [(-P, a / p)]
    totA = S - P * u / p - u / eta + u - P * a / p  # (a,S-a)->(a-u,.)->(a,.-u/eta)->(0,.)
    Cw = list(R)
    totC = S - P * u / p
    ws = [(B, totB), (A, totA), (Cw, totC)]
    out = []
    for w, tot in ws:
        out.append(w + [(-rho, tot / rho)])
    L = max(sum(h for _, h in w) for w in out)
    out = [w + ([(F(0), L - sum(h for _, h in w))] if L > sum(h for _, h in w) else []) for w in out]
    return pre, out


def lower_bound(a, b, p, q, beta, eta, S, m, check_oracle=True, u=None, v=None):
    P = p + q; C = a + b
    rh = max(a / (beta * p), b / (beta * q))
    reset = [(C / rh / eta, rh)]
    pre, ws = words(a, b, p, q, beta, eta, S, u, v)
    # tree
    nodes = {0: (None, None, None)}
    kids = {}
    def child(par, seg):
        k = (par, seg)
        if k not in kids:
            n = len(nodes); nodes[n] = (par, seg[0], seg[1]); kids[k] = n
        return kids[k]
    front = [0]
    for e in range(m):
        new = []
        for n in front:
            x = n
            for s in pre:
                x = child(x, s)
            for w in ws:
                y = x
                for s in w + (reset if e < m - 1 else []):
                    if s[1] > 0:
                        y = child(y, s)
                new.append(y)
        front = new
    caps = (a, b); pw = (p, q)
    # candidate LP (lossy edges)
    lp = CertLP(); ev = lp.var()
    s1 = lp.var(); s2 = lp.var(ub=b)
    lp.add({s1: 1, ev: -1}, '==', a); lp.add({s2: 1}, '==', b)
    state = {0: ([s1, s2], {}, F(0))}
    paths = {0: []}
    for n in sorted(nodes):
        if n == 0:
            continue
        par, r, h = nodes[n]
        paths[n] = paths[par] + [(r, h)]
        pst, pue, pk = state[par]
        ns, ue, k = lossy_edge(lp, pst, caps, pw, beta, eta, r, h, ev)
        tot = dict(pue)
        for j, v in ue.items():
            tot[j] = tot.get(j, 0) + v
        state[n] = (ns, tot, pk + k)
        if tot:
            lp.add(tot, '<=', -(pk + k))
    leaves = [n for n in front]
    if check_oracle:
        for n in leaves:
            if oracle_zero(caps, pw, beta, eta, paths[n]) is False:
                raise SystemExit('CHECK FAILED: original oracle not zero on a word')
    status, up, low = lp.solve({ev: 1})
    return up, low, len(nodes), len(leaves)


def lossy_edge(lp, prev, caps, pw, beta, eta, r, h, ev=None):
    ns = []; net = {}
    for i in range(2):
        if ev is not None and i == 0:
            s = lp.var(); lp.add({s: 1, ev: -1}, '<=', caps[0])
        else:
            s = lp.var(ub=caps[i])
        c = lp.var(ub=beta * pw[i] * h); d = lp.var(ub=pw[i] * h)
        lp.add({s: 1, prev[i]: -1, c: -1, d: 1}, '==', 0)
        net[d] = net.get(d, 0) + 1; net[c] = net.get(c, 0) - 1 / eta
        ns.append(s)
    if r < 0:
        lp.add(net, '>=', 0); lp.add(net, '<=', -r * h)
        return ns, {k: -v for k, v in net.items()}, -r * h
    if r > 0:
        lp.add(net, '<=', 0); lp.add(net, '>=', -r * h)
    else:
        lp.add(net, '==', 0)
    return ns, {}, F(0)


def oracle_zero(caps, pw, beta, eta, path):
    """Exact check that the original fleet has a zero-UE schedule on path
    (a feasible LP point with all UE zero, verified in exact arithmetic)."""
    lp = CertLP()
    s0 = [lp.var(ub=caps[0]), lp.var(ub=caps[1])]
    lp.add({s0[0]: 1}, '==', caps[0]); lp.add({s0[1]: 1}, '==', caps[1])
    st = s0
    for (r, h) in path:
        st, ue, k = lossy_edge(lp, st, caps, pw, beta, eta, r, h)
        if ue:
            row = dict(ue)
            lp.add(row, '<=', -k)       # UE of this interval = 0
    status, val, low = lp.solve({})
    return status == 'optimal'


if __name__ == '__main__':
    cases = [
        dict(a=F(1), b=F(12), p=F(1), q=F(1), beta=F(1), eta=F(1, 2), S=F(10), ms=[1, 2, 3, 4, 5, 6]),
        dict(a=F(2), b=F(30), p=F(1), q=F(2), beta=F(1, 2), eta=F(4, 5), S=F(20), ms=[1, 3, 5, 7]),
        dict(a=F(1), b=F(8), p=F(2), q=F(1), beta=F(3), eta=F(9, 10), S=F(6), ms=[1, 3, 5]),
        dict(a=F(3, 2), b=F(20), p=F(1), q=F(1), beta=F(1), eta=F(19, 20), S=F(14), ms=[2, 5]),
        dict(a=F(1), b=F(4), p=F(1), q=F(1), beta=F(1), eta=F(1, 2), S=F(3), u=F(1, 3), v=F(1), ms=[1, 2, 3, 4, 5]),
        dict(a=F(1), b=F(5), p=F(2), q=F(1), beta=F(1, 2), eta=F(1, 4), S=F(9, 2), u=F(1, 5), v=F(1), ms=[1, 2, 3, 4, 5]),
    ]
    import sys as _s
    if len(_s.argv) > 1: cases = cases[int(_s.argv[1]):int(_s.argv[1]) + 1]
    for c in cases:
        for m in c['ms']:
            uu = c.get('u', c['a']); vv = c.get('v', c['a'])
            up, low, nn, nl = lower_bound(c['a'], c['b'], c['p'], c['q'], c['beta'], c['eta'], c['S'], m, u=uu, v=vv)
            pred = (uu + vv) * m * (1 - c['eta']) / (1 + m * (1 - c['eta']))
            if low is None or low < pred:
                raise SystemExit('CHECK FAILED: LP bound below the energy-argument bound')
            print(json.dumps({k: str(v) for k, v in c.items() if k != 'ms'} | {'m': m, 'nodes': nn, 'words': nl,
                  'tree_min_eps': str(up), 'exact_lower_bound': str(low), 'predicted': str(pred)}), flush=True)

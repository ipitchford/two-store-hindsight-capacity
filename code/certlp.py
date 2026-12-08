"""LP with exact rational optimality certificate.

Solve with HiGHS (floating point), rationalise primal x and dual multipliers,
then verify EXACTLY (Fractions): primal feasibility, dual feasibility and equal
objective values.  Weak duality then proves the value is the exact optimum.
If certification fails the caller is told (never silently accepted).
"""
from fractions import Fraction as F
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix


class CertLP:
    def __init__(self):
        self.ub = []      # upper bounds (Fraction or None)
        self.rows = []    # (dict, sense, rhs)

    def var(self, ub=None, lb=F(0)):
        self.ub.append(None if ub is None else F(ub))
        return len(self.ub) - 1

    def add(self, coefs, sense, rhs):
        self.rows.append(({k: F(v) for k, v in coefs.items() if v != 0}, sense, F(rhs)))

    def solve(self, obj, den=10**7):
        n = len(self.ub)
        ub_rows = []; eq_rows = []
        for coefs, sense, rhs in self.rows:
            if sense == '<=':
                ub_rows.append((coefs, rhs))
            elif sense == '>=':
                ub_rows.append(({k: -v for k, v in coefs.items()}, -rhs))
            else:
                eq_rows.append((coefs, rhs))

        def mat(rows):
            r = []; c = []; v = []
            for i, (co, _) in enumerate(rows):
                for k, val in co.items():
                    r.append(i); c.append(k); v.append(float(val))
            return coo_matrix((v, (r, c)), shape=(len(rows), n)).tocsr() if rows else None
        cvec = np.zeros(n)
        for k, v in obj.items():
            cvec[k] = float(v)
        bounds = [(0, None if u is None else float(u)) for u in self.ub]
        res = linprog(cvec, A_ub=mat(ub_rows), b_ub=[float(r) for _, r in ub_rows] or None,
                      A_eq=mat(eq_rows), b_eq=[float(r) for _, r in eq_rows] or None,
                      bounds=bounds, method='highs')
        if res.status == 2:
            return 'infeasible', None, None
        if not res.success:
            raise RuntimeError(res.message)
        Q = lambda z: F(float(z)).limit_denominator(den)
        x = [Q(v) for v in res.x]
        # exact primal feasibility, with a repair: snap tiny bound violations
        for j in range(n):
            if x[j] < 0:
                x[j] = F(0)
            if self.ub[j] is not None and x[j] > self.ub[j]:
                x[j] = self.ub[j]
        cF = [F(0)] * n
        for k, v in obj.items():
            cF[k] = F(v)
        pobj = sum(cF[j] * x[j] for j in range(n))
        for co, r in ub_rows:
            if sum(v * x[k] for k, v in co.items()) > r:
                return 'uncertified', float(res.fun), None
        for co, r in eq_rows:
            if sum(v * x[k] for k, v in co.items()) != r:
                return 'uncertified', float(res.fun), None
        # dual: c = A_ub^T yu + A_eq^T ye + zu + zl, yu<=0, zu<=0, zl>=0
        yu = [Q(v) for v in res.ineqlin.marginals] if ub_rows else []
        ye = [Q(v) for v in res.eqlin.marginals] if eq_rows else []
        yu = [min(v, F(0)) for v in yu]
        red = list(cF)
        for i, (co, _) in enumerate(ub_rows):
            for k, v in co.items():
                red[k] -= v * yu[i]
        for i, (co, _) in enumerate(eq_rows):
            for k, v in co.items():
                red[k] -= v * ye[i]
        # split reduced cost into zu<=0 (needs finite ub) and zl>=0
        dobj = sum(yu[i] * r for i, (_, r) in enumerate(ub_rows)) + sum(ye[i] * r for i, (_, r) in enumerate(eq_rows))
        for j in range(n):
            if red[j] < 0:
                if self.ub[j] is None:
                    return 'uncertified', float(res.fun), None
                dobj += red[j] * self.ub[j]
        return ('optimal' if dobj == pobj else 'bounds'), pobj, dobj

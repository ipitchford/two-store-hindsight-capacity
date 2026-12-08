"""Exact values of the thresholds stated in the paper (Fractions, no floating point).

For two stores with energies (a, b), discharge powers (p, q), ordered a/p <= b/q:
  H = (p b - q a)/(p + q)            proportional requirement (Section 2)
  eps_star = min(a, H)               lossless threshold (Theorem 1)
  L(eta) = a + min(a, eta P (H - a)/(p + eta q))   lossy lower bound, H > a, eta < 1 (Theorem 4)
Prints one JSON line per example; exits non-zero if an internal identity fails.
"""
from fractions import Fraction as F
import json
import sys


def fail(msg):
    raise SystemExit("CHECK FAILED: " + msg)


def H_of(a, b, p, q):
    return (p * b - q * a) / (p + q)


def eps_star(a, b, p, q):
    return min(a, H_of(a, b, p, q))


def lossy_lower(a, b, p, q, eta):
    H = H_of(a, b, p, q)
    if H <= a:
        return H          # narrow regime: exact value H for every eta (Corollary 3)
    P = p + q
    u_max = eta * P * (H - a) / (p + eta * q)
    return a + min(a, u_max)


EXAMPLES = [
    # label, a, b, p, q
    ("equal power, b=2", F(1), F(2), F(1), F(1)),
    ("equal power, b=3", F(1), F(3), F(1), F(1)),
    ("equal power, b=10", F(1), F(10), F(1), F(1)),
    ("equal power, b=100", F(1), F(100), F(1), F(1)),
    ("2h and 10h stores, equal power", F(2), F(10), F(1), F(1)),
    ("(a,b)=(2,24), (p,q)=(1,2)", F(2), F(24), F(1), F(2)),
]
ETAS = [F(9, 10), F(4, 5), F(1, 2)]


def main():
    for label, a, b, p, q in EXAMPLES:
        if a / p > b / q:
            fail("examples must satisfy a/p <= b/q")
        H = H_of(a, b, p, q)
        es = eps_star(a, b, p, q)
        rec = {"example": label, "a": str(a), "b": str(b), "p": str(p), "q": str(q),
               "short_duration": str(a / p), "long_duration": str(b / q),
               "H": str(H), "eps_star_lossless": str(es)}
        for eta in ETAS:
            L = lossy_lower(a, b, p, q, eta)
            if H > a and not (a < L < H or (L == 2 * a and 2 * a <= H)):
                fail("lossy lower bound outside (a, H] for " + label)
            if H > a and L >= H:
                fail("lossy lower bound reached H")
            rec["L_eta_" + str(eta)] = str(L)
            rec["L_eta_" + str(eta) + "_decimal"] = round(float(L), 4)
        print(json.dumps(rec))
    # identity used in the text: H - L = (H - a) p (1 - eta)/(p + eta q) when a < H <= 2a
    for (a, b, p, q) in [(F(2), F(10), F(1), F(1)), (F(3), F(10), F(2), F(1)), (F(1), F(4), F(1), F(2))]:
        H = H_of(a, b, p, q)
        for eta in ETAS:
            if a < H <= 2 * a:
                L = lossy_lower(a, b, p, q, eta)
                if H - L != (H - a) * p * (1 - eta) / (p + eta * q):
                    fail("gap identity")
    print(json.dumps({"status": "threshold values computed; identities hold"}))


if __name__ == "__main__":
    main()

"""Draw threshold.pdf: required short-store addition relative to a, against the
duration ratio (b/q)/(a/p), for equal discharge powers p = q.

Lossless (Theorem 1): eps*/a = min(1, (r - 1)/2).
Proportional requirement: H/a = (r - 1)/2 (upper bound for every efficiency).
Common efficiency eta < 1 (Theorem 4): lower bound L/a = 1 + min(1, eta (r - 3)/(1 + eta)) for r > 3.
Needs matplotlib.  Usage: python make_figure.py OUTPUT.pdf
"""
import sys
import matplotlib
matplotlib.use("pdf")
import matplotlib.pyplot as plt

out = sys.argv[1] if len(sys.argv) > 1 else "threshold.pdf"
plt.rcParams.update({"font.family": "serif", "font.size": 9, "pdf.fonttype": 42})
rs = [1 + 0.01 * i for i in range(1, 900)]
fig, ax = plt.subplots(figsize=(5.2, 3.1))
ax.plot(rs, [(r - 1) / 2 for r in rs], color="0.55", lw=1.0, ls="--",
        label=r"proportional requirement $H/a$ (upper bound for all $\eta$)")
ax.plot(rs, [min(1.0, (r - 1) / 2) for r in rs], color="black", lw=1.8,
        label=r"lossless threshold $\epsilon_*/a$")
styles = [(0.9, "-."), (0.5, ":")]
for eta, ls in styles:
    xs = [r for r in rs if r > 3]
    ax.plot(xs, [1 + min(1.0, eta * (r - 3) / (1 + eta)) for r in xs], color="tab:red",
            lw=1.3, ls=ls, label=r"lower bound with common efficiency $\eta=%.1f$" % eta)
ax.set_xlim(1, 10)
ax.set_ylim(0, 3.2)
ax.set_xlabel(r"duration ratio $(b/q)/(a/p)$, equal powers $p=q$")
ax.set_ylabel(r"short-store addition $/\ a$")
ax.axvline(3, color="0.8", lw=0.6)
ax.legend(loc="lower right", frameon=False, fontsize=7.5)
fig.tight_layout()
fig.savefig(out)
print("wrote", out)

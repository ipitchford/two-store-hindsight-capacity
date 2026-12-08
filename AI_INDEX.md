# AI index: Exact capacity needed to replace hindsight

How much extra energy a real-time operator of two storage units needs to match a perfectly informed one. Version 0.1.0-candidate, DOI [10.5281/zenodo.24978709](https://doi.org/10.5281/zenodo.24978709) (concept DOI 10.5281/zenodo.24978708). Author: Anonymous. Unrefereed research candidate; internal AI-assisted checking only.

## Context
Electricity systems with much wind and solar power need storage of several durations. Studies that size storage fleets usually schedule them as if the future were known; a real operator acts without that knowledge, so a fleet that is large enough under hindsight scheduling can fall short in operation. The paper asks how much energy capacity must be added for a real-time operator of two stores, a shorter store (energy a, power p) and a longer store (energy b, power q), to leave no more demand unserved than the original stores would under a perfectly informed schedule, on every residual-demand trace.

## Claims and where they are checked

| Claim | Paper location | Evidence in this package |
|---|---|---|
| Exact lossless threshold: the least addition to the shorter store is min{a, H}, H = (pb - qa)/(p + q); doubling the shorter store always suffices | Theorem 1, Section 2.3 | written proofs (Sections 3-5); [code/indep_check.py](code/indep_check.py) and [code/necessity_check.py](code/necessity_check.py) |
| Four-number description of all best hindsight states; emulator with capacities (2a, b) | Lemma 2, Lemma 4, Sections 3 and 4.1 | written proofs; exact comparison with certified hindsight linear programmes on 400 random instances, [code/results/indep_check.txt](code/results/indep_check.txt) |
| Zero-preview continuous-time controller; proportional construction when H <= a | Propositions 5 and 6 | written proofs; [code/indep_check.py](code/indep_check.py) |
| Necessity for every fixed finite preview, randomised controllers and extra long capacity; M episodes force M/(M+1) of the threshold | Proposition 7, Corollary 8, Section 5 | written proofs; exact scenario-tree minima for 7 parameter sets, previews 0-3, [code/results/necessity_check.txt](code/results/necessity_check.txt) |
| Common efficiency, H <= a: H is exact for every efficiency; exact criterion for any number of stores when tau <= 2 t0 | Theorem 9, Remark 10, Corollary 11, Section 6.2 | written proofs |
| Common efficiency eta < 1, H > a: the requirement is at least min{2a, a + eta(p+q)(H - a)/(p + eta q)} > a (discontinuous lossless limit) | Theorem 12, Section 6.3 | written proof; exact certified lower bounds in [code/lossy_lower_bound.py](code/lossy_lower_bound.py), outputs `code/results/lossy_lower_bound_case0.txt` to `case5.txt` |
| Worked values (Table 3, Figure 1), including 2 h and 10 h stores of equal power: threshold 2, proportional 4, lower bound 74/19 (about 3.89) at 90% efficiency | Table 3, Figure 1, Section 2.4 | [code/thresholds.py](code/thresholds.py), [code/results/thresholds.txt](code/results/thresholds.txt), [code/make_figure.py](code/make_figure.py), [threshold.pdf](threshold.pdf) |

The proofs carry the claims; the computations are exact safeguards on finite instances. Every linear-programme value is certified by an exactly checked primal-dual pair ([code/certlp.py](code/certlp.py)).

## Replay
From `code/`, run `python -B -O run_all.py` (Python 3.10 or later with numpy and scipy; about ten minutes, mostly the necessity check). See [README.md](README.md), [REPLAY_RECEIPT.md](REPLAY_RECEIPT.md) and [ENVIRONMENT.txt](ENVIRONMENT.txt). The recorded outputs are in [code/results/](code/results/).

## Related work
Evans, Tindemans and Angeli (2019) and Zachary et al. (2021) give non-anticipatory optimal scheduling of heterogeneous stores in discharge-only and equal-duration settings; Evans (2019, Ch. 8) shows that unity efficiency is needed for a future-independent optimum; Zachary (2025) reports that foresight-based dimensioning can understate storage needs. Li, Shetty, Poolla and Varaiya (2021) define the price of causality for resource procurement, including proportional allocation and batteries. In online buffering, Bienkowski and Madry (2008) track the set of optimal offline states for two packet buffers, and Kim (2004), as reported by Goldwasser (2010, section 5), shows that a doubled buffer, split between two packet classes, makes a non-preemptive online policy optimal; whether either result implies the other is not known.

## Scope and limits
Idealised model: one connection, no network, outages, leakage or data; a common charge-to-discharge power ratio; free transfers between stores. The criterion is worst-case regret against the stores' own hindsight schedule, not a reliability standard such as expected unserved energy, and the threshold is forced only by long runs of adverse episodes. Nothing is claimed about how often such weather occurs. Open: the exact value with losses when H > a, three or more stores beyond tau <= 2 t0, finite horizons and unequal power ratios. Unrefereed candidate.

## Assurance
Internal AI-assisted checking only: a five-role AI-assisted review of the earlier technical write-up, two independent AI proof audits (the second on this manuscript, including Theorem 12), exact rational computations with certified linear programmes, and a clean replay of every computation at release. These are AI-assisted checks, not human peer review. Nobody was contacted. See [REVIEW.md](REVIEW.md) and [RESEARCH_GATES.json](RESEARCH_GATES.json).

## Licences
Text, figure, recorded outputs and documentation: CC0-1.0. Code: MIT (may also be treated as CC0). Fonts embedded in the PDFs keep their own licences (GUST for Latin Modern, DejaVu; see licences/). See [LICENSE.md](LICENSE.md) and [licences/](licences/). Digests: [SHA256SUMS](SHA256SUMS).

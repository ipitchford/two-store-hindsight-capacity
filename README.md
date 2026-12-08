# Exact capacity needed to replace hindsight

Start with **manuscript.pdf**.

Version 0.1.0-candidate. DOI: [10.5281/zenodo.24978709](https://doi.org/10.5281/zenodo.24978709) (all versions: [10.5281/zenodo.24978708](https://doi.org/10.5281/zenodo.24978708)).

Electricity systems use energy stores of different durations, and studies that size them often schedule them as if the future were known. A real operator does not know the future. The paper asks how much energy capacity must be added for a real-time operator of two stores to leave no more demand unserved than the original stores would under a perfectly informed schedule, on every possible residual-demand trace.

The main results are:

- For two lossless stores, a short store (energy a, power p) and a long store (energy b, power q), the exact addition to the short store is min{a, (pb − qa)/(p + q)}. The second term is what a proportional ("virtual battery") design needs. The first means that doubling the shorter store always suffices.
- A controller with no forecast achieves this. Below it, no controller succeeds, even with a perfect forecast of any fixed length or with randomisation. The threshold is forced only by long sequences of adverse episodes: M episodes force only M/(M + 1) of it.
- With one common conversion efficiency η < 1, the cap at a fails. When the proportional requirement exceeds a, the required addition exceeds min{2a, a + η(p + q)(H − a)/(p + ηq)}, where H = (pb − qa)/(p + q). The lossless value is therefore a discontinuous limit as η approaches 1. When the proportional requirement is at most a, it is exact for every common efficiency, and an exact criterion holds for any number of stores.

The model is idealised. It has no network, outages, leakage or data. It assumes one charge-to-discharge power ratio for both stores and free transfers between them. The criterion is worst-case regret against hindsight, not a reliability standard. The paper does not estimate how often adverse sequences occur.

The research, proofs, computations and drafting were carried out with AI assistance. The manuscript has not been peer reviewed. `REVIEW.md` records the AI-assisted checking that was done. Author: Anonymous.

## Reproduce the checks

The checks need Python 3.10 or later with numpy and scipy (HiGHS). From `code/`, run:

~~~sh
python -B -O run_all.py           # full run, as recorded in results/
python -B -O run_all.py --quick   # 40 controller instances instead of 400
~~~

`run_all.py` runs each check in a single-threaded child process. It writes the output to `results/<name>.txt` and prints PASS or FAIL. No script uses `assert`, so `-O` is safe. The checks are:

- `indep_check.py` runs the frontier, emulator and continuous-time controller, and the proportional controller, in exact rational arithmetic. It compares them with exactly certified hindsight linear programmes on random instances.
- `necessity_check.py` solves scenario-tree linear programmes for the necessity family, with and without preview. It confirms failure just below the threshold.
- `lossy_lower_bound.py` covers the lossy family of Theorem 12. It certifies that the original fleet has zero unserved energy on every word, and gives exact lower bounds for the required addition.
- `thresholds.py` computes the values in Table 3.
- `certlp.py` is the shared linear-programme layer. HiGHS solves each programme, and the rationalised primal and dual solutions are then checked in exact arithmetic.

To redraw the figure, run `python -B make_figure.py ../threshold.pdf`, which needs Matplotlib. To rebuild the PDF, run `latexmk -pdf manuscript.tex` or `tectonic manuscript.tex`.

## Files

- `manuscript.tex`, `manuscript.pdf`, `threshold.pdf`: the paper and its figure.
- `code/`: the scripts and `results/` (recorded outputs).
- `REVIEW.md`: the record of AI-assisted checking. It is not peer review.
- `LICENSE.md`, `licences/`: CC0 1.0 for text and figure, MIT for code, and the font licences.
- `SHA256SUMS`: digests of every other file.

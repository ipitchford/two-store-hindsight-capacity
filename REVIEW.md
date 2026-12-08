# Record of AI-assisted checking

This file records how the manuscript was checked. All of the checking was AI-assisted. **It is not peer review.** No human referee has assessed the paper. It lists the objections raised and what was done about each.

## What was done

1. **Structured multi-role review of the earlier technical write-up.** Five roles worked independently: editor, proof checker, domain specialist, planning perspective and devil's advocate. The proof checker went through every step by hand. A separate floating-point computation compared the frontier recursion, the potential inequality and the emulator with hindsight linear programmes on 600 random instances. No step of the proof was found to be false. Most objections concerned presentation, positioning and over-claiming.
2. **Independent proof audits by a second AI system, two rounds.** Round 1 covered the earlier write-up: the frontier, emulator, necessity, finite preview and continuous-time controller, plus the common-efficiency note. Round 2 covered this manuscript: the new lossy lower bound (Theorem 12), and every proof rewritten or completed during revision. The auditor was asked only for counterexamples and gaps.
3. **Independent exact computations.** These are in `code/`, with recorded outputs in `code/results/`. All arithmetic is rational, and every linear-programme value is certified by an exactly checked primal–dual pair. Appendix A of the manuscript describes them.
4. **Replay of the earlier verification scripts.** The scripts that accompanied the earlier write-up were re-run: thirteen verifiers and three worked examples, all exiting with status 0. They are superseded by `code/` and are not included.
5. **Prior-art check.** The primary sources cited in Section 7 were read from open copies. There are two exceptions: Kim (2004) is described only as reported in Goldwasser's survey, and theorem numbers for Li et al. refer to the arXiv version.

## Objections and dispositions

### Correctness and completeness of proofs

| Objection | Disposition |
|---|---|
| The maximum-service formula d = min{D, Ph, S, U+qh, V+ph} was stated without derivation. | Derived in the proof of Lemma 2 ("Maximum service"). |
| The cost lower bound after a deficit was asserted with "consequently". | Two-line argument via M(s) − φ(s) ≤ d̄ added (Lemma 2, "Cost lower bound"). |
| Surplus propagation of the potential was shown by one example. | Every term is now treated, by which entry of g binds (Lemma 2). |
| Emulator: combinations in which a lower endpoint is 0 were omitted. | All nine combinations are listed. The zero cases use λ′, μ′ ≥ 0 (Lemma 4). |
| An intermediate claim, "V′ − a ≤ V − a", is false as stated. Counterexample: a = b = p = 2, q = β = 1. | Replaced by V′ − a ≤ V − a + ph − d ≤ μ + ph − d, which is what the argument needs (Lemma 4). |
| The use of the common charging ratio β was hidden. | Stated where the βh terms cancel in the surplus step (Lemma 4). Listed in the assumptions table. Unequal ratios are an open problem. |
| Continuous time: service must be linear on each plan piece, and breakpoints must not depend on the controller's state. | d(0) = 0 and linearity on the first piece are stated. Breakpoints are those of the frontier functions, and the semigroup property rules out accumulation (Proposition 5, Remark 3). |
| Proportional construction: dominance must hold at every horizon simultaneously. | A prefix-optimality proof of the greedy single battery was added (Proposition 6). |
| Necessity: the feasibility of z^B was justified by a stronger condition than it needs. | Separated: z^B needs pt_c ≤ qΔ, and the B pulse needs Pt_c < qΔ (Proposition 7). The B-continuation drain is now stated explicitly. |
| Common efficiency: the n-store necessity relied on a fork construction that was not given. | The general-fleet witness family is written out in Theorem 9, with prefix demand Ph/L, endpoints P_i t_0 and E_i − P_i h, and the continuations and reset. |
| Common efficiency: the scalar coupling's bus comparison. | Rewritten case by case: drift max(A, r) on deficits, subadditivity of g_η, and upper reflection (Theorem 9). |

### Over-claiming and positioning

| Objection | Disposition |
|---|---|
| "Exact capacity" without saying that the threshold is forced only by unboundedly many adversarial episodes. | Corollary 8 shows that M episodes force only Mε*/(M+1), and the exact tree minima for the family equal Mpt_c/(M+1). The point is stated in the introduction, the README and the open problems. |
| The quantifier order of "every finite preview" was not stated. | Stated after Theorem 1: for each ℓ and ε there is a family. Growing, imperfect and probabilistic forecasts, and a single fixed operating period, are excluded. |
| The criterion could be mistaken for a reliability standard. | It is called worst-case regret against hindsight, not expected unserved energy or loss-of-load expectation, in the abstract, the introduction and the assumptions table. |
| The novelty sentence was uncited, and the relation to the price-of-causality, storage-scheduling and online-buffering literature was missing. | Section 7 was added. It cites eight sources and gives one differentiating paragraph per line of work. It makes no priority claim. The analogy with buffer doubling (Kim, via Goldwasser) is stated, and it is noted that we do not know whether either result implies the other. |
| Process language ("independent reviewer", "receipt", "ledger") and verification counts sat next to the proof. | Removed from the paper. The verification is in Appendix A, described as finite safeguards. |
| The paper lacked an introduction, model figure, notation and assumptions tables, and signposting. | Added: a plain-language introduction with the fork example, Tables 1–3, Figure 1, a proof outline and a reading guide. |

### Extensions requested

| Suggestion | Outcome |
|---|---|
| Common efficiency, wide regime (η < 1, H > a): settle whether a still suffices. | It does not. Theorem 12 proves ε*(η) ≥ min{2a, a + ηP(H−a)/(p+ηq)} > a. The lossless threshold is therefore a discontinuous limit. The family was found by exact scenario-tree linear programmes and then proved analytically. The exact tree minima equal the proof's finite-M bound. The exact value, and whether 2a suffices, remain open. Finite preview in this regime is not claimed. |
| n > 2 stores. | No short argument was found. The reasons are recorded in Section 8: subset bounds in the frontier, interacting ordering inequalities, and allocation of the aggregate shortfall. Theorem 9 settles any number of stores when τ ≤ 2t_0. |
| Bounded-horizon premium. | Recorded as open. Corollary 8 gives the family-specific value. |
| Tightness of the potential, and an explicit example. | Two worked examples and a six-fleet table were added (Table 3). Tightness of c + φ(s) as the exact cost to reach s is not claimed. |

### Second-round audit of the revised manuscript

The second-round audit checked the lossy lower bound (Theorem 12) in full and found no gap. It covered the original fleet's zero-UE schedules on every word, the common fork state under zero preview, both waste bounds, the min–max step, the 3^M ratchet, extra long capacity and randomisation. It also made an exact attempt to beat the bound by acting during the prefix, drain or reset, which failed. It found no gap in Lemmas 2 and 4, Propositions 5 and 6, or Theorem 9, including the case of branch-dependent actions during neutral cycles. It supplemented the algebra with finite exact-rational falsification checks.

It found two scope defects concerning extra long-store capacity f, both now fixed:

| Objection | Disposition |
|---|---|
| Proposition 7 put the finite family before "for any f ≥ 0". A family uniform in f is impossible: with enough extra long capacity, a fixed finite family can be served. | Quantifiers reordered: for every fixed f there is a family depending on ℓ, ε and f. Theorem 1's statement, "adding any finite capacity to the long store does not lower ε*", already has this order. |
| Corollary 8's condition ε < Mpt_c/(M+1) holds only for f = 0. Exact counterexample: a = p = q = β = 1, b = 3, t_c = 1/2, M = 1, ε = 0, f = 1/2. | Corollary 8 now states f = 0 and gives the general condition ε < (Mpt_c − f)/(M+1). Theorem 12's statement for f is phrased per fixed f in the same way. |

## What remains unchecked or open

- The proofs are informal mathematics, not a proof-assistant certificate. The computations are finite safeguards.
- The exact value of ε*(η) for η < 1 and H > a; finite preview in that regime; three or more stores beyond τ ≤ 2t_0; unequal charging ratios; finite-horizon premiums.
- Kim (2004) was not read in the original. Its content is cited as reported by Goldwasser (2010, §5).

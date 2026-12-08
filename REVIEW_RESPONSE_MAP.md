# Review response map: OperatorBench V1

Each criticism in the three reviews of the preview (from reviewers at the GPT-6.2, GLM and Grok model families),
the triage item it belongs to (F1–F21 fixed by us, C1–C11 decisions only Mate's founder can make), and where
`main_v1.tex` answers it. Section numbers are those of the compiled `main_v1.pdf`. Statuses were written while
V1's data was still being built; every number the map marks "pending" now ships with the paper and the ledger,
and the hardened split's final size is seven tasks (one earlier task is voided; see the changelog).

Status:

- **Answered**: the paper answers it now, from data that exists.
- **Answered, data pending**: the method and text are in place; the numbers render as *pending* until the runs, builds
  or freezes they depend on exist, then fill in from the ledger with no edit to the paper.
- **Open**: a fix we committed to in the triage that is not built yet. Listed at the end.
- **Founder**: needs a decision, budget, document or signature that only Mate's founder can give (a C-item).

## Astra review

| # | Criticism | Item | Where V1 answers it | Status |
|---|---|---|---|---|
| A1 | The real split selects for failure (40 candidates, 26 builds, 10 kept after Gemini 4 Carbon failed twice), then draws conclusions about real stores and how often such cases arise | F9, F6 | §3.1 Splits (hardened split labelled as selected, "does not estimate how often such cases arise"); §3.3 routine split and data tracks drawn by pre-registered seeded rules with no model in the loop; §5.1; §7 "The hardened split" | Answered; routine and track results data pending |
| A2 | Synthetic tasks were kept only if a status-trusting script failed, so its 0/150 is guaranteed by construction | F11 | §3.6 natural draws (one task in five, never re-drawn) as controls; §4 "The status-trusting baseline"; §5.1 status-trusting answer on unfiltered routine tasks | Answered (routine); synthetic data pending |
| A3 | How often would an agent trained to distrust statuses flag a legitimate payment? | F11, F19 | §5.5 Controls and false alarms: error rate on tasks whose status-trusting answer is right | Answered, data pending |
| A4 | Astra's 84% synthetic figure covers 19 of 150 tasks with no task list | F2 | §4 Runs and statistics (every model runs every task, k per split; provider failures rerun, missing answers count as unsolved); Table 7 shows runs graded per model | Answered; synthetic test runs data pending |
| A5 | Repetition: every order in USD, 11 refund-note strings, 7 support texts, a prompt that names the anomaly | F12, F13 | §3.6 (generated text with per-store staff habits and vocabularies, shared gateway names, numbering gaps, several wording variants per family, Canadian stores oversampled for currency); §3.2 (questions never name a column, app, tag or anomaly) | Answered |
| A6 | The failure explanation outruns the numbers: "Other" holds most wrong fields; 51 wrong fields vs 95%; 83 vs 63 runs | F4, F3 | §4 Runs and statistics (one versioned run ledger, grades recomputed from frozen keys); every number generated from `ledger_v1.json`; §3.5 mechanism catalogue | Answered for counts; catalogue columns data pending |
| A7 | Agreement on a key is weaker than evidence; wants the reference calculation, decisive rows, and settlement, carrier or merchant confirmation | F17, C4 | §3.4 Builders (solve.py from the pack alone, derivation, decisive rows for data tracks), Checkers, Adjudication; §7 "Who checks the keys" | Answered in part; external confirmation is **Founder (C4)** |
| A8 | The grader's right/wrong feedback left a card-approval disagreement unexplained | F15 | §8 Release: dev keys and a solution note per task are public; hidden splits return aggregate scores only | Answered |
| A9 | Network access, training rights and a deliverable dataset are separate facts; 200,000 stores, 6 PB and $12B are not shown by the release | F21, C9 | §1 "Company context" paragraph, labelled as company statements the release does not show; base rates stated over connected stores only (§3.5) | Answered; evidence is **Founder (C9)** |
| A10 | Generator, gold keys, independent solvers and run logs are absent from the release | F15, F16, F3 | §8 Release (generator, dev keys, harness, grader); §4 run ledger | Answered |
| A11 | The store platform's terms on AI training, derived data, merchant consent and onward transfer | C1 | §3.8 Rights status and Table 5 (conditions per source); signed licensing agreements cover every source and counsel has reviewed | Answered (C1) |
| A12 | Offer a lab-designed pilot: 30–50 fresh tasks across 15+ newly cleared merchants, sampling rule chosen by the lab, routine work plus exceptions plus genuine manual payments | C6 | §3.3 routine split is Mate's side of the same design; §5.5 controls | **Founder (C6)** |
| A13 | A license should turn on a transfer experiment against equal-compute training, measured on fresh merchants: exact completion, material dollar errors, unnecessary refunds, cost per accepted workflow | C7, F19 | §7 "No transfer test" (protocol written, `protocols/TRANSFER_TEST_PROTOCOL.md`); §4 material money error | **Founder (C7)**; cost per solved task is Open (F19) |
| A14 | Rights-cleared, repeatable volume | C8 | §3.8 | **Founder (C8)** |

## GLM review

| # | Criticism | Item | Where V1 answers it | Status |
|---|---|---|---|---|
| G1 | The headline rests on 10 tasks; Wilson intervals are huge; "no model solves more than a third" is a thin basis for the framing | F5, F9, F21 | Abstract rewritten; §3.3 routine and data-track splits; §4 task-level rates with intervals over tasks; §7 "Sample sizes" | Answered; routine and track numbers data pending |
| G2 | Selection, key process and harness differences confound the sim-to-real gap; the abstract leads with it | F8, F7, F21 | Abstract no longer leads with a gap; §5.4 compares synthetic and routine real stores, both unfiltered; §6 harness ablation | Answered, data pending; the Carbon-filtered synthetic control (F8) is Open |
| G3 | Cross-model comparisons are confounded by five harnesses | F7, C11 | §4 one sandboxed API harness for all nine models; §6 Ablations (vendor CLIs) | Answered |
| G4 | Paper and leaderboard disagree (111/118 vs 66/70) | F1 | §8: the leaderboard takes its numbers from the same ledger; `results_v1.json` is written by `results_v1.py` | Answered in the paper; the page must be switched to `results_v1.json` (Open) |
| G5 | No human baseline | C5 | §7 "Who checks the keys" (protocol written, not run) | **Founder (C5)**: budget |
| G6 | The public kit is about 10 templates × 16 stores from 7 catalogs, 30 fixed states, all US and USD | F12, F13 | §3.6 (rebuilt generator, wording variants, currencies, calibration Table 4 and Figure 2) | Answered; dev and test splits are still being built |
| G7 | A test order sits in the monthly-close period with no rule for it | F13 | §3.2 (every question states how cancelled and test orders count); Appendix B (R1 wording: "Cancelled and test orders left out") | Answered |
| G8 | Two of ten real keys were wrong at first: a 20% initial error rate | F17 | §3.4 Builders (disclosed), Adjudication (routine change counts), Change log and freeze; §7 "Key error" | Answered; external measure is **Founder (C4)** |
| G9 | The simulator is not in the repository; trap rates cannot be checked | F16, F10 | §8 Release (generator and seeds); §3.6 calibration against §3.5 base rates | Answered |
| G10 | Keys sit on a server behind per-field feedback that allows binary search | F15 | §8 Release (dev keys public; hidden splits aggregate scores only; one score per model version and setting) | Answered |
| G11 | The "independent checker" is internal; no external verification | F17, C4 | §3.4 Checkers (two other model families), Adjudication; §7 "Who checks the keys" | Answered in part; **Founder (C4)** |
| G12 | Repo hygiene: one day, one committer, no tests or CI | F20, C10 | §8 Release (tests, CI, changelog, checksums, data card) | Answered; history and community are **Founder (C10)** |

## Grok review

| # | Criticism | Item | Where V1 answers it | Status |
|---|---|---|---|---|
| K1 | The public half is already CC BY and lacks the skill; the private half is 10 filtered tasks with a key-error history, mixed harnesses and no chain of title | F9, F7, F17, C1 | §3.3 (pre-registered real splits), §4 (one harness), §3.4 (keys, freeze), §3.8 (rights) | Answered; rights are **Founder (C1)** |
| K2 | Three assets are bundled: synthetic split, simulator, real split | F21 | Table 1 (splits) and §8 (what is public, what is held out) | Answered |
| K3 | The simulator's signature does not transfer, so licensing the generator buys the wrong thing | C7 | §7 "No transfer test"; §5.4 synthetic against routine real | **Founder (C7)**; data pending |
| K4 | The synthetic corpus is a labelled puzzle: import tag marks unscanned labels, an app id marks exchanges, a phrase list marks staff shorthand, gateway names as labels | F12 | §3.6 (rebuilt text generator, shared gateway and source names) | Answered |
| K5 | Other generator tells: gapless order numbers, USD only, US only, seven reused verticals, identical end timestamps, rare summary-column lies | F12 | §3.6 and Table 4, Figure 2 (numbering gaps, currencies, summary columns calibrated to measured rates); export moment drawn per store | Answered |
| K6 | Questions name anomalies; 150 tasks are 10 families stamped across 16 worlds; monthly close has 6 templates | F13 | §3.2 (never names an anomaly); §3.6 (wording variants per family) | Answered |
| K7 | The monthly-close return rule is grammatically unresolved | F13 | Appendix B (routine R1 wording); Amendment 3 stated definitions (§3.3) | Answered for real tasks; synthetic wording rewritten in the generator |
| K8 | Carbon was the filter, yet Figure 1 and the abstract compare it | F6 | Table 7 (dagger), Figure 1 (hollow dot), §5.3 ("we show it but do not compare it") | Answered |
| K9 | Rates treat runs as independent; Carbon had 23 runs and others 10; no task-level rate | F5 | §4 Runs and statistics (same k for every model; task-level headline; pass@k, pass^k; bootstrap over tasks) | Answered |
| K10 | Harnesses differ; the released harness is not the one behind the table; Grok Expert and Grok 4.20 plotted as one | F7 | §4 (one API harness, released in the kit); §6 (vendor CLIs as an ablation); only Grok 4.20 Reasoning through the API is reported | Answered |
| K11 | Synthetic denominators move (111/118 vs 66/70; finance 41/44 vs 28/28); Opus, Fable, Astra on 18–19 of 150 tasks; dropping unfinished tasks inflates rates | F1, F2 | §4 (failures rerun, missing answers count as unsolved, every task); Table 7 runs column; §8 leaderboard from the same ledger | Answered; synthetic data pending |
| K12 | Two real keys corrected after a model's answer; keys movable after evaluation; no frozen hash; no third-party accountant; no human baseline; "re-derived" is not an agreement rate | F17, C4, C5 | §3.4 (agreement rates, adjudication counts, salted commitments, no key change without voiding); Table 10 freezes; §7 | Answered in part; fresh blind re-derivation of all 10 hardened keys is Open (1 of 10 done); **Founder (C4, C5)** |
| K13 | "The books" here exclude payouts, fees, reserves, chargebacks, gift-card liability and FX; checkout advertised but not reported | F14, F21 | §7 "Synthetic-only work" (payouts, disputes, fees synthetic only; scope stated); checkout is no longer claimed | Answered |
| K14 | The 0/150 baseline is true by construction and says nothing about how hard a real month is | F10, F11 | §3.5 base rates (share of stores whose status-trusting total is wrong in a month); §5.1 status-trusting answer on unfiltered routine tasks | Answered |
| K15 | De-identification is not a training right; chain of title runs through merchants, customers, platform and processor | C1 | §3.8 Rights status (signed licensing agreements, counsel reviewed) | Answered (C1) |
| K16 | Pseudonymous histories can be personal data; tax by state plus volume can re-identify a merchant; small anonymity set | C2 | §3.7 (pseudonymised, not anonymous; re-identification risk named; review not yet done) | **Founder (C2)** |
| K17 | No representation that Mate's own models were not trained on the held-out packs; exclusivity must cover mechanism labels; adverse selection | C3 | Not a paper claim; the paper makes none | **Founder (C3)** |
| K18 | Scale claims (6 PB, 200,000 stores, $12B) are representations | C9 | §1 "Company context" | **Founder (C9)** |
| K19 | Repo pushed in a minute with no history; the filming guide offers to explain wrong answers; the synthetic split is a dev set | F20, F15, C10 | §8 Release (dev split named as a development number; tests, CI, changelog; per-field grading of hidden tasks removed) | Answered; history is **Founder (C10)** |
| K20 | Wants a frozen real pack with a hash before new runs and no key change without voiding | F17 | §3.4 Change log and freeze; Table 10 | Answered (hardened split frozen; routine and tracks freeze before runs, data pending) |
| K21 | Wants independent double annotation by accountants, plus months they did not select | C4 | §7; `protocols/EXTERNAL_AUDIT_PACK.md` | **Founder (C4)** |
| K22 | Wants natural base rates per mechanism and how often a mechanism moves a monthly number | F10 | §3.5, Table 3, Appendix E | Answered |
| K23 | Wants the idiosyncratic evidence in the real files: are real packs as labelled as synthetic ones? | F18 | — | Open: the "tell test" (a rule solver built from synthetic tells, run on both splits) is not built |
| K24 | Wants a pre-registered transfer test in one harness with task-level pass@k | C7 | §7; transfer protocol | **Founder (C7)** |
| K25 | Wants training-scale volume with row-level labels, payouts and disputes | C8 | — | **Founder (C8)** |
| K26 | An agent trained here will void legitimate phone orders | F11 | §3.6 natural draws and controls; generated genuine typed payments; §5.5 | Answered, data pending |
| K27 | Every result needs one published harness matching the reported runs, full-split denominators and the leaderboard reconciled | F7, F2, F1 | §4, §8 | Answered; leaderboard wiring Open |

## Open items (committed fixes not yet built)

1. **F8 selection-matched control.** Apply the "Carbon failed it" filter to synthetic tasks and compare models on both
   filtered sets. Not built. V1 compares unfiltered synthetic against unfiltered routine real tasks instead (§5.4).
2. **F17 fresh blind re-derivation of the 10 hardened keys.** Done 3 December: every field of all ten keys (101)
   re-derived by two independent adjudicators (one blind, records first), judge where they differed. 94 upheld; h17
   gained a joint reading (no run changes); h25 voided after the freeze because the two rounds' judges disagree
   (`bank_v1/VOIDED_AFTER_FREEZE.json`). Headline over 9 tasks; sensitivity rows: 10 tasks with frozen keys, and with
   h25's alternative reading. `ledger_v1.py` implements both (`voided_after_freeze`, `sensitivity_voided`).
3. **F18 tell test.** Built: `analysis/tell_audit/TELL_AUDIT.md` (V2.0, V1 build 1, build 2; build 3 in progress).
4. **F19 cost per solved task.** `paper/cost_v1.py` with `paper/prices_v1.json` (providers' list prices, 3 Dec 2026). Not yet in the paper.
5. **F4 mechanism catalogue.** `analysis/mechanisms/` holds builder reports only. `results_v1.py` reads
   `analysis/mechanisms/catalogue.json` (shape in its docstring) and fills Table 3's task columns.
6. **F1 leaderboard.** The mate-web page must read `paper/results_v1.json` (written from the same ledger) so the page and
   paper cannot disagree.
7. **Data the paper waits for.** Routine, data-track and synthetic-test freezes and runs; the dev split (Appendix C);
   the Claude API reruns on the hardened split (in progress).

## V1 recritique (7 December 2026, A15–A26): what changed in this release

The recritique re-read V1 from a licensing desk. It credits the protocol rebuild and the pilot, and objects as
follows. Our responses, by status:

Answered in this release:

- **A19 / abstract precision.** The abstract now states the field-level gain with the control's money-error
  movement shown (54.5%), and states that strict task-level solves --- the protocol's primary --- do not separate
  (+2.9 points, −2.4 to +8.7). §6.7 prose carries the control's money-error number next to the trained arm's.
  "Moves every metric by at most 1.4 points" (an earlier abstract wording) was wrong for money errors and is
  withdrawn.
- **A16 / the 91% sentence.** The abstract now qualifies it in place: most of the baseline's misses come from
  misreading store time, returns and payment policy, not fictitious records. §4.5 and the limitations already
  carried the split (33% with the post-checkout add-on trigger, 7.3% without); the abstract now agrees with them.
- **A25 / changelog and version gap.** The changelog's "other nine tasks" is corrected to seven scored. The
  repository PDF is now the 7 December build (the one with §6.7 and Table 11); the transfer-pilot registrations
  V2–V4, the pilot result data and the table generator are added to the release with checksums, so the public
  repository no longer contradicts the supplied paper on whether the transfer pilot ran.

Acknowledged, founder-gated (unchanged in kind, now sharper in scope):

- **A15 / unbundling.** Eval (P2) and training rights (P3/P4) are separate SKUs; the paper's §4.8 licence
  paragraph already separates them and the pricing conversation will too.
- **A22 / rights.** Specimen agreements, the re-identification test and exclusivity representations are founder
  items (C1–C3); the response map keeps them open rather than claiming them.
- **A20 / keys and checker contamination.** The Astra-checker fingerprint is disclosed in the paper (§6.7 note
  and Table 3's ‡); we agree the clean comparison is Gemini 4 Neon's routine row and do not dispute reading V1's
  cross-model table with that in mind.
- **A17 / sim-to-real, A18 / hardened n=7, A21 / marketing causal core, A23 / scale, A24 / construct.** All
  four are stated with intervals and limitations in the paper; the recritique's readings of them are consistent
  with ours. Where they counsel against citing the hardened number or the pair-prediction ceiling as headline
  claims, the paper already keeps them subordinate to the routine split.
- **A26 / a transfer study trained on real packs.** The registered protocol anticipates it; the 27B pilot is the
  in-house probe. The lab-side study (fresh merchants, buyer-chosen sampling, real-pack arm, $ per accepted
  workflow) is C7, and this release is what a lab would need to begin it.

## Founder decisions (C-items)

C1 rights and chain of title; C2 privacy review and re-identification test; C3 training and exclusivity
representations; C4 external key audit (protocol and budget ready); C5 human baseline (protocol and budget ready); C6 a
lab-designed pilot and the commercial offer; C7 transfer test with a lab; C8 training-scale volume; C9 evidence for the
scale claims; C10 repository history and community. C11 (Claude in the same harness) is resolved: all nine models run
in one harness (§4).

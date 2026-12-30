# Publication audit and 2027 plan

Prepared 30 December 2026. Sources: your Gmail (OpenReview and venue notifications), the four research repositories (who-pays-compression, ICLR-HOUCINE and its AISTATS branches, AAAI/icml with qlink, ICLR), the OpenReview search API, the Drive notebooks, and venue pages. Two things could not be read from here: the ICLR 2027 meta-review of #59244 and the full AISTATS review texts (both sit behind your OpenReview login). Section 7 lists everything unverified.

---

## 1. Where the record stands

| # | Paper | Venue | Result | What happened |
|---|---|---|---|---|
| 1 | Who Pays for Compression? (multilingual PTQ) | NeurIPS 2026 AI4GOOD workshop, #243 | Rejected | Decision and review did not match; you wrote to the chairs twice |
| 2 | Who Pays for Compression? The Answer Depends on the Instrument | ICLR 2027, #59244 | Rejected 17 Dec 2026 | Meta-review not read here. ICLR accepted about 24% of roughly 45,000 |
| 3 | When Does Calibration Protect? A Geometric Damage Law for PTQ | MATH4AI workshop at AAAI-27, #95 | Accepted | Camera-ready 16 Jan 2027 (7 pages, AAAI format); poster 22 Feb, Montreal; optional Neural Computing and Applications special issue, 31 Mar |
| 4 | Budgeted Exploration in Volatile MDPs | NeurIPS 2026, #36831 | Desk reject 17 May | Reciprocal reviewing |
| 5 | Same | AAAI 2027, #44299 | Desk reject 27 Aug | No reciprocal reviewer nomination |
| 6 | Same | ICLR 2027, #59465 | Deleted 21 Sep | "Multiple submissions without qualified reciprocal reviewer" |
| 7 | When to Pay for Information: Budgeted Probing Under Regime Switching | AISTATS 2027, #2459 | Under review, decision 20 Jan 2027 | 4 reviewers, LLM feedback, preliminary meta-review with 7 points, rebuttal plus two rounds of new runs. Reviewer hzso on 1 Dec: "the rebuttal strengthens my support", but "concerns about methodological novelty and method superiority remain" |
| 8 | Verify Before You Consume (equivariance self-check for medical VLMs) | AIM workshop at NeurIPS 2026, #33 | Rejected (2 / 6 / 3), withdrawn | "Poorly written, written entirely with AI", no experimental details, randomly initialized vision tower, asked for false-pass and false-fail rates |
| 9 | Mozart in Metallica (consumer EEG arousal) | AAAI-27 Demo track | Rejected | 66 of 200 accepted |
| 10 | Who Chooses the Next Creator? (curatorial capture) | NeurIPS 2026 Creative AI track | Withdrawn 8 Oct | |
| 11 | Decomposing Apparent Leakage in Industrial Service-Parts Flows | EMNLP 2026 Industry track | Withdrawn 19 Jun | |
| 12 | Memory-Augmented RL for Hierarchical Graph Optimization of Dynamic BOMs | NeurIPS 2025 AI4Science workshop | Accepted (2025) | The one earlier publication |
| 13 | QLink: sender-side risk for quantized latent messages | None yet (branch named icml) | Pilot only | Design split on Qwen3-0.6B text, two test sets; held-out and VL models not run |

What the record says:

- Of 11 submissions in 2026, 3 never reached a reviewer (reciprocal reviewing) and 2 you withdrew. Only 6 were judged on content: 1 accept (a workshop), 5 rejects.
- The rejects share three causes. Evidence below the scale the paper's own claims demand (WPC used 15 languages while its own power analysis says 36 or more; the equivariance paper had no experiments). Novelty read as a combination of known parts (BE-MDP: "a standard detector with pacing"). Prose that reviewers flagged as machine-written (equivariance; the AISTATS AI-use statement is also unusually long).
- Meta's decline on 20 Nov said they "went with profiles that had a stronger publication record". What a screener sees today: one 2025 workshop paper and one 2027 workshop acceptance. Summer 2027 internship decisions at large labs are mostly made between January and March, so what matters is what is accepted, or at least on arXiv with code, by March.

---

## 2. The one structural fix: a qualified co-author

Reciprocal reviewing removed 3 of 11 submissions before review. The same rule now shapes ICML 2027: an author with no accepted paper at a listed venue may submit at most one paper, and the designated reviewer must hold such a paper by the abstract deadline (14 Jan). Workshop papers do not qualify.

Your supervisors at CentraleSupelec and GE HealthCare almost certainly qualify. Ask them this week to join the 2027 submissions as co-authors, with author order agreed in advance and their OpenReview profiles complete. This buys four things at once: more than one ICML slot, no further desk rejects, a senior human writing pass (the direct answer to the "written with AI" critique), and credibility that a single-author student paper does not get.

If AISTATS accepts on 20 Jan, you yourself qualify as a reciprocal reviewer for NeurIPS 2027 and later cycles.

---

## 3. Priority order

Ranked by what an internship screener at a large lab values, times how close each paper is to acceptance:

1. WPC scaled up (the "instrument" paper). LLM efficiency, the work Meta said "resonated". Target COLM 2027, with ICML 2027 only if a pilot confirms by 13 Jan.
2. BE-MDP / Houcin. Mature, rebuttal-hardened. Finish it with the least new effort: AISTATS, then UAI or RLJ if needed.
3. QLink. The most original idea, but the pilot is heading toward a negative policy result. Needs one decisive positive experiment, then NeurIPS 2027.
4. Laterality self-check. The GE HealthCare-aligned line. Real public data and MICCAI 2027.
5. EEG, curatorial capture, service-parts leakage: parked. No January time.

---

## 4. Paper by paper

### 4.1 WPC, the scaled "instrument" paper

State. The mechanism half is accepted at MATH4AI. The measurement half was rejected at ICLR. The numbers in `paper/tables/numbers.tex`: normalized in-subspace residual energy 0.21 to 0.28 under GPTQ against 1.00 for RTN and isotropic noise; 1.51x to 11.61x less damage than isotropic noise at equal error norm; on the decoder (Qwen2.5-1.5B, 4-bit, 15 FLORES languages) Spearman rho 0.900 for GPTQ against 0.402 for RTN, gap 0.475, p = 0.0033. Your own claim C12 says partial rho needs n >= 36 languages and the gap needs n of 60 to 150.

Likely objections (inferred from the paper; confirm against the meta-review): one decoder at 1.5B; 15 languages against your own power analysis; encoders scored by a masked-LM proxy are a dated instrument; "depends on the instrument" reads as inconclusive; the primary area "alignment, fairness, safety" sent it to reviewers who wanted a fairness contribution; bits-per-byte is not a deployment objective.

Fixes, as an experiment plan:

1. Languages: at least 40 from FLORES-200 (dev and devtest, parallel), spanning scripts and resource levels. This turns C12 from a complaint into a design decision.
2. Decoders: three families, two sizes each, all open: Qwen2.5 (1.5B, 7B), Llama 3.2 (1B, 3B), Gemma 3 (1B, 4B). Quantizers GPTQ, AWQ, RTN and norm-matched isotropic noise, at 4 and 3 bits, three calibration seeds.
3. Instruments: bits-per-byte on the parallel text, and one parallel downstream task (Belebele covers 122 languages with the same questions) so the "measure with the deployment objective" claim is tested rather than asserted.
4. Keep the bit-identical-weights 2x2 decomposition and the pre-registered decision rule. Move the encoders to an appendix.
5. Primary area next time: efficient inference or evaluation, not fairness.

Compute: GPTQ on a 7B model is about one A100-hour, minutes for the smaller models; bits-per-byte over 40 languages and 1,000 sentences is minutes per condition. The full grid is on the order of 100 A100-hours and fits the GCP runner you built for QLink. The bottleneck is writing, not compute.

Venues:

- ICML 2027 (abstract 14 Jan, paper 22 Jan). Spend the single slot here only if a 40-language pilot on two decoders is in by 13 Jan and the GPTQ-minus-RTN rho gap is at least 0.3 with p < 0.01 on both. Otherwise skip ICML this year.
- COLM 2027 (late March, date to verify). Primary target. LM-centric, and it rewards measurement methodology.
- ARR, the cycle after January, committed to EMNLP 2027. Fallback. The closest neighbours publish there: "Multilinguality after Quantization" (AACL Findings 2026), "Calibrating Beyond English" (EACL 2026), "Which Correct Answers Survive Quantisation?" (arXiv, Dec 2026). Cite and separate: they measure, you give the geometry, the protocol and the power analysis.

Also now: the ICLR submission is public on OpenReview after de-anonymization, so post the arXiv version in January so it exists for recruiters. The repository README's reason for staying private no longer holds; keep an anonymized mirror for double-blind venues.

### 4.2 Geometric damage law (MATH4AI at AAAI-27)

Must do: camera-ready by 16 Jan (7 pages); registration; travel for the 22 Feb poster in Montreal (AAAI runs a job fair and many lab recruiters attend; bring one-page summaries of WPC and QLink). The Neural Computing and Applications special issue (31 Mar) is a cheap journal entry: extend the workshop paper with the damage law across the new decoders, and keep it disjoint from the COLM paper (journal = mechanism and damage law across models; COLM = instrument, protocol, power).

### 4.3 BE-MDP / Houcin

State. AISTATS 2027 #2459, decision 20 Jan. You answered all seven points of the preliminary meta-review with new runs: three published costly-observation agents (AMRL-Q, Dyna-ATMQ, ACNO-OTP) under a hard budget; five other regime processes; Proposition 3, the relaxed bound; and the equal-knowledge run with learned constants. Your agent is ahead of the best published agent in 10 of 11 setting-budget pairs, but the margin at the binding budget on VRI-risk is +0.006, and the bound caps any possible lead there at 0.024. That is the "competitive rather than superior" problem in one line.

Plan A, accept on 20 Jan: camera-ready, arXiv the same week, code public, update CV and LinkedIn, and cite it in every pending application. You then qualify as a reciprocal reviewer for NeurIPS 2027.

Plan B, reject on 20 Jan: read the meta-review that day. Two additions reviewers cannot wave away:

1. A guarantee for the rule: a bound on the gap to the relaxed optimum as a function of the detector's delay, or a regret rate under geometric hazard with CUSUM delay. The relaxed bound already gives you the machinery.
2. One real or realistic regime-switching dataset with costly inspection, public only (Tennessee Eastman fault regimes, NASA C-MAPSS, or a public predictive-maintenance set). No GE data.

Venues after a reject: UAI 2027 (around 26 Feb, unconfirmed) is the natural home; RLJ with acceptance by 1 May for presentation at RLC 2027; NeurIPS 2027 (mid-May) only with both additions. Never send the identical PDF.

Lessons already in your own submission notes: the author list locks at the deadline; the name "Houcin" can reveal identity; keep the AI-use statement short and about tools.

### 4.4 QLink

State. Pre-registered protocol, pilot on Qwen3-0.6B text, 1,000 design items, two phrasings, two test sets. What the pilot shows:

- The predicted failure is real. The per-tensor shifted 6-bit grid flipped 811 and 644 of 1,000 readings; the per-channel shifted grid flipped 8 and 33. A confirmed mechanistic prediction, registered on 14 Dec before any run.
- The law predicts flips at least as well as the plain margin on per-channel and fine formats (ahead or tied in 19 of 20 cells, AUC 0.91 to 1.00), and worse than the margin on per-tensor int4 and int6 in all 8 cells. Cross-phrasing transfer holds on per-channel formats (AUC 0.89 to 0.98).
- Budgeted verification: law-guided VOI gains nothing reliable over the receiver's own confidence, and on int4 it loses by roughly 500 to 2,150 synthetic units.

As it stands this is a diagnostic paper with a negative policy result: a workshop paper, not an ICML main-track paper. What makes it a main-venue paper is the niche your own introduction names: choosing how aggressively to compress each item before sending. Add that experiment. Law-guided per-item format choice (int3_pc, int4_pc, int6_shift_pc, int8) under a bandwidth budget, using proxy phrasing A, against a uniform format at equal bytes, scored by held-out flips under phrasing B. If the law buys a lower flip rate at equal bandwidth, the paper has a positive headline and the VOI results become a secondary finding.

Runs: finish design and held-out for Qwen3-1.7B, Qwen3-VL-2B and VL-4B on the GCP runner (the notebooks and scripts exist). Target NeurIPS 2027 (mid-May), or COLM if the adaptive-compression result lands by March. ICML on 22 Jan is not realistic at held-out quality; do not spend the slot on it. Keep the repository rules (no GE data anywhere, synthetic worn-part labels only).

### 4.5 Equivariance self-check / laterality

Reviews said: writing reads as AI-generated, no experiments, a randomly initialized vision tower, and they asked for false-pass and false-fail rates. The brain MRI and chest X-ray manuscript is "in preparation".

Fix: real experiments on public data with ground-truth side. VinDr-CXR (bounding boxes give the side), RSNA pneumothorax (masks), BraTS (tumor hemisphere), MIMIC-CXR (laterality words in reports). At least three pretrained open models (MedGemma, Qwen3-VL, LLaVA-Med, CheXagent). Protocol: horizontal-flip test with the burned-in L/R markers masked, because the marker flips with the image and a marker-reading model would look wrong for the wrong reason; that confound is itself a finding. Report false-pass and false-fail rates per model and finding type, and the self-check's value as a gate in an agentic pipeline. A human writing pass before submission.

Venue: MICCAI 2027 (deadline usually mid to late February, verify; 8 pages). Well regarded by GE HealthCare and by health teams at large labs. ICCV (early March) only with a general-domain extension; not now. MIDL 2027 closed on 30 Nov.

### 4.6 Parked

EEG arousal: a demo for a later venue, no top-venue path. Curatorial capture: an essay, not a paper for this goal. Service-parts leakage: GE data constraints; its triage framing already lives in QLink.

---

## 5. Venue map for this cycle

Dates marked TBA or unconfirmed need checking on the venue page.

| Venue | Deadline | Fit | Paper |
|---|---|---|---|
| ACL 2027 via ARR | 4 Jan 2027 | Too soon | None. Next ARR cycle for WPC if COLM misses |
| IJCAI 2027 | abstract 4 Jan, paper 11 Jan (unconfirmed) | Too soon; conflicts with AISTATS review | None |
| ICML 2027 | abstract 14 Jan, paper 22 Jan | One slot unless a co-author qualifies | WPC scaled, only if the pilot passes by 13 Jan |
| AISTATS 2027 | decision 20 Jan | | BE-MDP |
| MATH4AI camera-ready | 16 Jan | | Damage law |
| MICCAI 2027 | about Feb (TBA) | Strong | Laterality |
| UAI 2027 | about 26 Feb (unconfirmed) | Strong | BE-MDP if AISTATS rejects |
| KDD 2027 cycle 2 | about Feb | Weak | None |
| ICCV 2027 | early Mar (TBA) | Weak now | None |
| COLM 2027 | late Mar (TBA) | Strong | WPC scaled |
| NCA special issue | 31 Mar | Journal | Damage law extended |
| RLJ / RLC 2027 | accepted by 1 May | Good | BE-MDP fallback |
| NeurIPS 2027 | mid-May (TBA) | Strong | QLink; BE-MDP with real data |
| CVPR 2027 | Closed | | |

---

## 6. The next four weeks

Week 1, to 6 Jan: ask the supervisors to co-author; draft the MATH4AI camera-ready; start the 40-language pilot on two decoders on GCP; open the ICLR meta-review and send me its points; post WPC to arXiv.

Week 2, to 13 Jan: pilot results and the ICML go or no-go; finish the camera-ready (due 16 Jan); download the laterality datasets and run the first flip tests; start QLink on Qwen3-1.7B.

Week 3, to 20 Jan: ICML abstract on 14 Jan if go; AISTATS decision on 20 Jan, then Plan A or B; ICML paper on 22 Jan if go.

Week 4, to 27 Jan: MICCAI draft from the laterality results; UAI version of BE-MDP under Plan B; QLink VL runs.

Rules to adopt from now on:

1. No submission without a qualified reciprocal reviewer on the author list.
2. Sample size set by your own power analysis before the run, not after.
3. One human writing pass on every paper; a short AI-use statement about tools.
4. Every pre-registered protocol carries one positive headline experiment, not only a diagnostic.
5. arXiv and public code the day a decision is final.

---

## 7. Not verified

- The ICLR 2027 meta-review and reviews of #59244. The forum needs your login. Paste them and I will map each point to Section 4.1.
- The AISTATS review texts. Only reviewer hzso's 1 Dec comment and your own reply drafts were available.
- The 2027 deadlines marked TBA or unconfirmed.
- Whether ICML 2027's list of qualifying venues includes AISTATS, and the exact dual-submission wording for registering an abstract while another venue's decision is pending. Check both before 14 Jan.

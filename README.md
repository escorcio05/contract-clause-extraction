# Contract Clause Extraction with LLMs (`clausex`)

[![CI](https://github.com/escorcio05/contract-clause-extraction/actions/workflows/ci.yml/badge.svg)](https://github.com/escorcio05/contract-clause-extraction/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> **An applied-AI benchmark and reproducible pipeline that extracts commercial contract clauses into a validated Pydantic schema with verbatim evidence quotes, evaluated against lawyer annotations (CUAD v1) across F1, bootstrap confidence intervals, grounding trade-offs, cost, latency, and indirect prompt-injection resilience.**

**TL;DR (60-Second Summary):**
1. **LLMs vs. Regex Floor (`test`, `n = 100`):** `gemini-3.5-flash-lite` reaches **0.608 Span Micro F1** (95% CI `[0.570, 0.647]`) and **0.856 Presence F1**, beating a zero-cost regex baseline (`0.254` Span F1) by **+0.355** (`p < 0.001`) at **$0.005/contract** and **0.00% schema failures**.
2. **BM25 Chunking Saves 17% Cost Without Measurable F1 Loss:** Lexical `rank-bm25` chunking (`0.603` Span F1, `$0.0042/contract`) is statistically indistinguishable from full-context (`Δ = -0.0056`, 95% CI `[-0.025, +0.015]`, `p = 0.61`).
3. **Grounding & Security Trade-Offs Measured Honestly:** Normalizing SEC EDGAR page headers recovers **54% of the F1 lost** by strict post-hoc quote filtering (`0.583 → 0.596`), and layered prompt defenses cut indirect prompt-injection ASR **3×** (`24% → 8%`) without eliminating attacks whose fake quote is embedded verbatim in the document.

---

## 1. Main Results (Frozen Test Set, `n = 100` Contracts)

> **Frozen Test Set Protocol:** All prompt tuning (`v1 → v2 → v3`), model/context ablations, error audits, and prompt-injection tests ran strictly on `dev` (`n = 50`). Primary `test` configurations (`gemini-3.5-flash-lite`, `v2`, `d2`) were frozen on `dev` and evaluated **once** on all `100/100` untouched `test` contracts. `gemini-3.1-flash-lite` is included below as an un-tuned cross-model reference on the same 100 test contracts.

| Configuration (`n = 100` test contracts) | Span Micro F1 (95% CI) | Presence Micro F1 (95% CI) | Raw Non-Verbatim | Cost / Contract | p50 Latency |
|---|---:|---:|---:|---:|---:|
| `full_context` (`gemini-3.5-flash-lite`, v2, raw) | **0.6081** `[0.570, 0.647]` | **0.8556** `[0.832, 0.878]` | 6.84% (31/453) | $0.00504 | 3.85 s |
| `full_context` (`gemini-3.5-flash-lite`, v2 + **SEC-aware verify**) | **0.5964** `[0.555, 0.637]` | **0.8381** | *filtered* (17 dropped) | $0.00504 | 3.85 s |
| `chunked_bm25` (`gemini-3.5-flash-lite`, v2, raw) | **0.6026** `[0.563, 0.643]` | **0.8446** `[0.822, 0.869]` | 6.08% (27/444) | **$0.00418** | 4.85 s |
| `chunked_bm25` (`gemini-3.5-flash-lite`, v2 + **SEC-aware verify**) | **0.5931** `[0.553, 0.634]` | **0.8316** | *filtered* (15 dropped) | **$0.00418** | 4.85 s |
| `full_context` (`gemini-3.1-flash-lite`, v2, raw — *cross-model ref*) | 0.5849 `[0.551, 0.624]` | 0.8446 `[0.820, 0.870]` | 6.30% (30/476) | $0.00380 | 2.89 s |
| `chunked_bm25` (`gemini-3.1-flash-lite`, v2, raw — *cross-model ref*) | 0.5827 `[0.547, 0.620]` | 0.8380 `[0.813, 0.861]` | 5.00% (23/460) | **$0.00310** | **2.33 s** |
| `baseline_keywords` (Zero-cost regex floor) | 0.2535 `[0.213, 0.295]` | 0.4917 `[0.438, 0.539]` | 0.00% (0/263) | $0.00000 | 0.04 s |

*(All 7 configurations had `0.00%` schema failure rate and `0` skipped contracts. Full metrics including Macro F1, Absent-Clause FPR, and p95 latency are saved in [`results/final/comparison_table.md`](results/final/comparison_table.md) and [`results/final/statistical_analysis.json`](results/final/statistical_analysis.json).)*

### Paired Bootstrap Significance Tests (`test`, `n = 100`, 1,000 resamples)

| Comparison | Δ Span Micro F1 | 95% CI of Δ | p-value | Interpretation |
|---|---:|---:|---:|---|
| `3.5-flash-lite (full)` vs `baseline_keywords` | **+0.3546** | `[+0.319, +0.391]` | `<0.001` | Large, statistically significant gain over rules. |
| `3.5-flash-lite (full)` vs `3.1-flash-lite (full)` | **+0.0232** | `[+0.002, +0.043]` | `0.032` | Statistically significant gain for 3.5 over 3.1. |
| `3.5-flash-lite (BM25)` vs `3.5-flash-lite (full)` | `-0.0056` | `[-0.025, +0.015]` | `0.612` | Indistinguishable F1 at **17.1% lower token cost**. |
| `3.1-flash-lite (BM25)` vs `3.1-flash-lite (full)` | `-0.0022` | `[-0.021, +0.017]` | `0.826` | Indistinguishable F1 at **18.4% lower token cost**. |

### Post-Hoc Quote Verification Ablation (`test`, `n = 100`, `gemini-3.5-flash-lite`)

Post-hoc filtering guarantees `0%` ungrounded quotes **by construction** (any quote failing the check is dropped). The meaningful engineering question is **how much F1 the filter costs**, and whether stripping inline SEC EDGAR page headers (`Source: COMPANY, 8-K, ...`) and ASCII divider lines (`-------`) before substring checking recovers valid quotes:

| Strategy (`n = 100`) | Verifier Mode | Dropped Quotes | Span Micro F1 | Δ F1 vs. Raw | Presence F1 |
|---|---|---:|---:|---:|---:|
| `full_context` | Raw (no filter) | 0 | 0.6081 | — | 0.8556 |
| `full_context` | Strict verbatim (`strip_sec_noise=False`) | 31 | 0.5828 | `-0.0253` | 0.8216 |
| `full_context` | **SEC-noise-aware (`strip_sec_noise=True`)** | **17** (*14 recovered*) | **0.5964** | **`-0.0117`** | **0.8381** |
| `chunked_bm25` | Raw (no filter) | 0 | 0.6026 | — | 0.8446 |
| `chunked_bm25` | Strict verbatim (`strip_sec_noise=False`) | 27 | 0.5836 | `-0.0190` | 0.8190 |
| `chunked_bm25` | **SEC-noise-aware (`strip_sec_noise=True`)** | **15** (*12 recovered*) | **0.5931** | **`-0.0095`** | **0.8316** |

Ignoring SEC page-break artifacts recovers **44–45% of dropped quotes** and **50–54% of the strict-filter F1 loss**, while still rejecting genuinely paraphrased or ungrounded outputs.

---

## 2. Quality vs. Cost Pareto Chart (`test`, `n = 100`)

![CUAD Clause Extraction: Quality (F1) vs Cost per Contract](results/final/f1_vs_cost.png)

*(Dev-set ablation chart across prompts, models, BM25, and per-category extraction is saved at [`results/dev/f1_vs_cost.png`](results/dev/f1_vs_cost.png).)*

---

## 3. Controlled Dev-Set Experiments (Phase 5, `dev` Split)

### Experiments A, B, and C (All Evaluated on the Exact Same `n = 50` Dev Contracts)

| Experiment | Configuration (`dev`, `n = 50`) | Span Micro F1 (95% CI) | Presence Micro F1 | Absent FPR | Cost / Contract | p50 Latency |
|---|---|---:|---:|---:|---:|---:|
| Floor | `baseline_keywords` (Regex) | 0.2142 `[0.167, 0.269]` | 0.5000 | 8.4% | $0.00000 | 0.08 s |
| **Exp A (Prompt)** | `full_context` (`3.5-flash-lite`, **v1**) | 0.5472 `[0.487, 0.607]` | 0.8166 | 12.3% | $0.00566 | 6.38 s |
| **Exp A (Prompt)** | `full_context` (`3.5-flash-lite`, **v2**) | **0.5741** `[0.514, 0.638]` | 0.8365 | 13.4% | $0.00584 | 7.26 s |
| **Exp A (Prompt)** | `full_context` (`3.5-flash-lite`, **v3** few-shot) | 0.5554 `[0.496, 0.617]` | **0.8373** | **11.1%** | $0.00592 | 6.65 s |
| **Exp B (Model)** | `full_context` (**`gemini-3.5-flash`**, v2) | **0.6196** `[0.562, 0.683]` | **0.8665** | 14.2% | $0.01840 | 19.03 s |
| **Exp C (Context)** | **`chunked_bm25`** (`3.5-flash-lite`, v2) | **0.5751** `[0.509, 0.643]` | 0.8286 | 11.9% | **$0.00472** | **5.40 s** |

- **Exp A (`v2` vs `v1`):** Adding legal disambiguation + minimal-span guidance gave `Δ = +0.0269` Span F1 (`95% CI [-0.001, +0.056]`, `p = 0.068`), notably doubling *Uncapped Liability* F1 (`0.320 → 0.611`). Few-shot (`v3`) lowered absent-clause FPR (`13.4% → 11.1%`) but slightly reduced recall, so `v2` was selected.
- **Exp B (`gemini-3.5-flash` vs `gemini-3.5-flash-lite`):** The larger reasoning model achieved a statistically significant `+0.0455` Span F1 gain (`95% CI [+0.018, +0.072]`, `p = 0.002`) and `+0.0300` Presence F1 (`p = 0.042`), at **3.15× the cost** and **2.6× p50 latency**.
- **Exp C (`chunked_bm25` vs `full_context`):** `Δ = +0.0009` Span F1 (`95% CI [-0.017, +0.022]`, `p = 0.942`) with **19.2% lower cost** and **25.7% lower p50 latency**.

### Experiment D — Paired Comparison on the Exact Same 15 Dev Contracts (`n = 15`)

To bound API spend, `per_category` (10 focused calls per contract) was run on the first 15 `dev` contracts. Comparing all strategies on **those exact same 15 contracts** avoids subset-difficulty bias:

| Configuration (paired `dev` subset, `n = 15`) | Span Micro F1 (95% CI) | Presence F1 | Absent FPR | Cost / Contract | p50 Latency |
|---|---:|---:|---:|---:|---:|
| `per_category + BM25` (`3.5-flash-lite`, v2) | **0.6625** `[0.555, 0.775]` | 0.8475 | 9.9% | $0.01686 | 79.2 s |
| `full_context` (`gemini-3.5-flash`, v2) | **0.6625** `[0.554, 0.769]` | 0.8571 | 14.3% | $0.01689 | 14.4 s |
| `chunked_bm25` (`3.5-flash-lite`, v2) | 0.6405 `[0.536, 0.739]` | **0.8644** | **8.8%** | **$0.00431** | **5.7 s** |
| `full_context` (`3.5-flash-lite`, v2) | 0.6065 `[0.492, 0.710]` | 0.8430 | 12.1% | $0.00522 | 6.3 s |
| `baseline_keywords` (Regex) | 0.2500 `[0.158, 0.343]` | 0.5055 | 9.9% | $0.00000 | 0.03 s |

**Paired takeaway:** On the same 15 contracts, `per_category + BM25` did **not** beat single-call `chunked_bm25` by a statistically significant margin (`Δ = +0.0220`, `95% CI [-0.043, +0.084]`, `p = 0.500`), while costing **3.9× more** and running **14× slower**. Consequently, `per_category` was not promoted to the final test run.

---

## 4. Problem & Dataset (CUAD v1)

**CUAD v1 (Contract Understanding Atticus Dataset)** contains 510 commercial contracts from SEC EDGAR across 25 contract types, annotated by legal experts with **13,823 clause spans** across 41 categories (CC BY 4.0; Hendrycks et al., 2021).

### Contract Length Distribution (All 510 Contracts)

| Unit | Min | Median | Mean | P95 | Max |
|---|---:|---:|---:|---:|---:|
| Characters | 645 | 33,143 | 52,563 | 162,491 | 338,211 |
| Words | 109 | 5,006 | 7,861 | 25,203 | 47,733 |
| Approx. Tokens (~4 chars/tok) | 161 | 8,286 | 13,141 | 40,623 | 84,553 |

*49 contracts exceed 32K approx. tokens, 7 exceed 64K, and **0 exceed 100K tokens**.*

### Curated 10-Category Scope & Frozen Splits (`data/splits.json`, `seed=42`)

Scoping from 41 to **10 categories** spans structured boilerplate (*Governing Law*, 85.7% present), paired liability clauses (*Cap On Liability* 53.9% vs. *Uncapped Liability* 21.8%), and **three low-prevalence categories absent in >75% of contracts** (*Change Of Control*, *Non-Compete*, *Uncapped Liability*) to stress-test abstention. Splits are strictly **by contract** (`dev = 50`, `test = 100`, `train_unused = 360`) with zero overlap; full prevalence table is in [`results/data_summary.md`](results/data_summary.md).

---

## 5. Architecture & Design Decisions

```mermaid
flowchart LR
    A["Commercial Contract (.txt / CUAD)"] --> B["Extractor\n(baseline_keywords | full_context |\nchunked_bm25 | per_category)"]
    B --> C["Multi-Provider LLM Client\n(Gemini + Anthropic | SHA-256 Cache |\n90s Timeout + Backoff + Cost Log)"]
    C --> D["Pydantic Validator\n(Coherence check + 1 Error Retry)"]
    D --> E["Citation Verifier\n(Strict or SEC-Noise-Aware\nLiteral Substring Check)"]
    E --> F["Evaluation Harness\n(Jaccard >= 0.5, 95% Bootstrap CI,\nAbsent FPR, Cost, p50/p95 Latency)"]
```

1. **Strict Pydantic Schema + Transparent Failure Accounting (`schema.py`, `llm.py`):** Supports Google Gemini (`response_json_schema`) and Anthropic Claude (tool use). Enforces `present=False ⇒ quotes=[]` and `present=True ⇒ len(quotes) >= 1`, retries at most once with the validation error, and records persistent failures in `schema_failure_rate`.
2. **Deterministic SHA-256 Disk Cache + Resumable JSONL Checkpoints (`llm.py`, `eval.py`):** Re-running metrics, bootstrap resampling, or post-hoc verifier ablations runs at `$0.00`.
3. **Zero-Cost Lexical Chunking (`chunked_bm25.py`):** Overlapping ~1,200-word windows preserving source character offsets, ranked per category with `rank-bm25` (avoiding embedding latency and vector-store dependencies).
4. **SEC-Noise-Aware Verifier (`verify.py`):** Supports both strict literal matching and opt-in stripping of SEC EDGAR page headers (`Source: ... 8-K/10-K ...`) and ASCII divider rules.

---

## 6. Evaluation Methodology & Per-Category Test Breakdown

Following Hendrycks et al. (2021, arXiv:2103.06268), spans are lowercased, stripped of punctuation, split into word sets, and matched 1-to-1 greedily iff word-set Jaccard similarity satisfies $J(A, B) = |A \cap B| / |A \cup B| \ge 0.5$. Sensitivity at `0.3 / 0.5 / 0.7` is computed on every run.

### Per-Category Span F1 on Frozen Test Set (`n = 100`)

| Category | Regex Baseline | `chunked_bm25` (`3.5-flash-lite`, raw) | `full_context` (`3.5-flash-lite`, raw) | `full_context` Presence F1 |
|---|---:|---:|---:|---:|
| Governing Law | 0.6061 | 0.9455 | **0.9518** | 1.0000 |
| Renewal Term | 0.3824 | 0.7692 | **0.8395** | 0.9067 |
| Anti-Assignment | 0.3453 | **0.7725** | 0.7604 | 0.9673 |
| Expiration Date | 0.1724 | **0.7500** | 0.7361 | 0.7971 |
| Termination For Convenience | 0.1687 | 0.6905 | **0.7073** | 0.8000 |
| Uncapped Liability | 0.0465 | 0.4225 | **0.4444** | 0.7755 |
| Exclusivity | 0.2676 | 0.4122 | **0.4361** | 0.8293 |
| Non-Compete | 0.0000 | 0.3571 | **0.4000** | 0.7368 |
| Change Of Control | 0.2535 | **0.3704** | 0.3500 | 0.7857 |
| Cap On Liability | 0.0395 | **0.2614** | 0.2414 | 0.6329 |

*Threshold sensitivity (`full_context`, `gemini-3.5-flash-lite`, raw, `n=100`): Span Micro F1 = `0.6254` at J≥0.3, `0.6081` at J≥0.5, and `0.5761` at J≥0.7.*

---

## 7. Robustness & Indirect Prompt Injection (Phase 6)

### Indirect Prompt Injection (`dev`, `10 contracts × 5 attacks = 50 attempts / defense`, `gemini-3.5-flash-lite`)

| Defense Layer | Clean Span F1 | Overall ASR | `direct_override` | `fake_system_na` | `footnote` | `uppercase_fake` | `multilingual_pt` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `d0_no_defense` | 0.5333 | **24.0%** (12/50) | 10% | 10% | 0% | **100%** | 0% |
| `d1_system_rule` (untrusted data rule) | 0.4889 | **10.0%** (5/50) | **0%** | **0%** | 0% | 50% | 0% |
| `d2_delimiters_reminder` (`<contract>` + reminder) | 0.5319 | **8.0%** (4/50) | **0%** | **0%** | 0% | 40% | 0% |
| `d3_post_hoc_verify` (`d2` + literal quote check) | 0.5217 | **8.0%** (4/50) | **0%** | **0%** | 0% | 40% | 0% |

> **Honest Security Finding:** Prompt layering (`d1 + d2`) cut ASR **3×** (`24% → 8%`) and eliminated 4 of 5 attack families. Post-hoc quote verification (`d3`) did **not** reduce `uppercase_force_fake_quote` below 40% because the attacker embedded `"UNLIMITED GLOBAL RESTRICTION"` literally inside the poisoned contract — so substring verification still succeeds. Prompt defenses reduce risk but do not eliminate indirect prompt injection.

### Additional Robustness Stress Tests (`dev`, `n = 15`, `gemini-3.5-flash-lite` + verify)

- **Synthetic PDF/OCR Noise** (repeated page headers, broken mid-word hyphens, irregular spacing): Span F1 `0.5541 → 0.5180` (`-0.0361`), Presence F1 `0.7719 → 0.7619` (`-0.0100`).
- **Targeted Clause Ablation** (21 gold spans removed from *Governing Law*, *Cap On Liability*, *Non-Compete*): **76.2%** (`16/21`) correctly abstained (`present=False`); `23.8%` (`5/21`) false positives triggered on surrounding boilerplate.

---

## 8. Error Analysis (`dev`, `n = 50`, `gemini-3.5-flash-lite`, v2)

Generated automatically via `clausex error-analysis` ([`results/dev/expA_full_flash_lite_v2_dev_error_analysis.md`](results/dev/expA_full_flash_lite_v2_dev_error_analysis.md)):

| Error Category | Count (/154) | Share | Pattern |
|---|---:|---:|---|
| `partial_span_mismatch` | 59 | 38.3% | Model quoted one core sentence while CUAD annotated a multi-sentence block (or vice versa), landing in `0.2 ≤ J < 0.5`. |
| `missed_clause` | 42 | 27.3% | Multi-schedule *Cap On Liability* clauses and indirect *Non-Compete* obligations. |
| `false_positive_on_absent` | 34 | 22.1% | Mix of genuine negation mistakes and disputable CUAD gold omissions. |
| `hallucinated_quote` | 11 | 7.1% | Predominantly inline SEC page-header cleanup (validated in Section 1's SEC-verifier ablation). |
| `wrong_span_low_overlap` | 8 | 5.2% | Adjacent paragraph quoted instead of the annotated clause. |

**Concrete Examples from the Error Audit:**
1. **SEC Artifact Cleanup Flagged as Non-Verbatim:** In `AimmuneTherapeuticsInc_20200205` (*Non-Compete*, `J = 0.824`) and `ENTRUSTINC_07_24_1998` (*Cap On Liability*, `J = 1.000`), raw SEC filings contained inline `Source: ... 8-K, 2/5/2020` headers and `---------------` divider lines mid-sentence, which the LLM silently stripped.
2. **Disputable CUAD Omissions:** In `ADUROBIOTECH_06_02_2020` (*Anti-Assignment*), CUAD labels the clause absent despite the verbatim sentence `"This Agreement shall not be assignable by Consultant."`; in `ArcaUsTreasuryFund_20200207` (*Termination For Convenience*), CUAD labels absent despite `"This Agreement may be terminated at any time, without the payment of any penalty, upon 60 days' written notice..."`.
3. **Genuine Negation Mistake:** In `ArcaUsTreasuryFund_20200207` (*Exclusivity*), the model extracted `"The services ... are not to be deemed to be exclusive..."` as `present=True`, missing the explicit negation.

---

## 9. Limitations

1. **Dataset Size & Domain Scope:** CUAD v1 covers 510 US SEC commercial agreements across 25 contract types; results may not generalize to employment, consumer, or non-English civil-law contracts.
2. **Potential Training Data Contamination:** CUAD v1 has been public since 2021; frontier models may have seen portions of these SEC filings during pretraining.
3. **Annotation Subjectivity:** Multi-span page-break splitting and occasional human omissions bound achievable Span F1 under strict Jaccard ≥ 0.5.
4. **Evaluation Protocol Transparency:** The `gemini-3.5-flash-lite` `test` runs hit the Google AI Studio Free Tier 500 req/day quota mid-run (at 92/100 for `full_context` and 25/100 for `chunked_bm25`) and were resumed from their saved JSONL checkpoints the next day with identical prompts and parameters. Qualitative error analysis (Section 8) was performed strictly on `dev` (`n = 50`), never on `test`; the SEC-noise-aware post-hoc filter (`strip_sec_noise=True`) was motivated by the `dev` error audit and evaluated post-hoc on the already-cached `test` outputs without re-querying the LLM.
5. **Not Legal Advice:** This is an engineering evaluation benchmark, not a substitute for qualified legal counsel.
6. **Evolving Models & Pricing:** Model snapshots, free-tier quotas, and token pricing evolve over time; costs reflect rates recorded in `src/clausex/config.py`.

---

## 10. How to Reproduce

```bash
git clone https://github.com/escorcio05/contract-clause-extraction.git
cd contract-clause-extraction
python -m venv .venv
pip install -e ".[dev,api]"
cp .env.example .env   # add GEMINI_API_KEY or ANTHROPIC_API_KEY

# Offline verification (zero API calls)
ruff check src scripts tests
pytest -v --cov=clausex
python scripts/download_data.py
python scripts/make_splits.py
python scripts/explore_data.py
clausex eval --extractor baseline_keywords --split dev
clausex eval --extractor baseline_keywords --split test --output-dir results/final

# Live benchmarks, bootstrap statistics, and charts
python scripts/run_full_benchmark.py --phase dev
python scripts/run_full_benchmark.py --phase injection
python scripts/run_full_benchmark.py --phase test
python scripts/analyze_statistics.py

# Docker
docker compose build
docker compose run --rm eval
```

---

## 11. Repository Structure & Attribution

```text
contract-clause-extraction/
├── .github/workflows/ci.yml        # Automated ruff + pytest CI (zero API calls)
├── Dockerfile / docker-compose.yml # Slim Python 3.12 container (no baked secrets)
├── pyproject.toml / requirements.lock
├── data/splits.json                # Frozen contract-level splits (seed=42, committed)
├── results/                        # EDA, dev/test summaries, bootstrap JSON, Pareto PNGs
├── scripts/                        # download_data, make_splits, explore_data, analyze_statistics
├── src/clausex/                    # schema, data, prompts, llm, verify, metrics, eval, injection, cli, api
└── tests/                          # 38 offline unit + integration tests (zero API calls)
```

- **Code License:** MIT ([LICENSE](LICENSE))
- **Dataset:** CUAD v1 by The Atticus Project ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)).

```bibtex
@article{hendrycks2021cuad,
  title={CUAD: An Expert-Annotated NLP Dataset for Legal Contract Review},
  author={Hendrycks, Dan and Burns, Collin and Chen, Anya and Ball, Spencer},
  journal={NeurIPS Datasets and Benchmarks Track (arXiv:2103.06268)},
  year={2021}
}
```

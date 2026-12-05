# Contract Clause Extraction with LLMs (`clausex`)

[![CI](https://github.com/escorcio05/contract-clause-extraction/actions/workflows/ci.yml/badge.svg)](https://github.com/escorcio05/contract-clause-extraction/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> **A production-grade pipeline that reads commercial contracts, extracts key legal clauses into a validated Pydantic schema with exact verbatim quotes, and is rigorously benchmarked against lawyer annotations (CUAD v1) — comparing models and context strategies across F1, hallucination rate, cost, latency, and indirect prompt-injection resilience.**

---

## 1. Main Results (Frozen Test Set, `n = 100` Contracts)

> **Frozen Test Set Rule:** All prompt iteration (`v1 → v2 → v3`), model/strategy ablations (Experiments A–D), error analysis, and prompt-injection defense tuning were conducted exclusively on the `dev` split (`n = 50`). The `test` split (`n = 100`) was evaluated **once** per frozen configuration.

| Configuration | Split Size | Span F1 (Micro, J≥0.5) | Span F1 (Macro) | Presence F1 (Micro) | Hallucination Rate | Absent-Clause FPR | Schema Failure | Cost / Contract | Latency p50 / p95 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `full_context` (`gemini-3.5-flash-lite`, v2, raw) | 92* | **0.6181** | **0.5948** | **0.8571** | 5.52% | 10.3% | 0.00% | $0.00517 | 3.88 / 46.7 s |
| `full_context` (`gemini-3.5-flash-lite`, v2 + **post-hoc verify**) | 93* | **0.5961** | 0.5700 | 0.8273 | **0.00%** | 10.2% | 0.00% | $0.00514 | 3.88 / 47.9 s |
| `full_context` (`gemini-3.1-flash-lite`, v2, raw) | 100 | **0.5849** | 0.5684 | 0.8446 | 6.30% | 13.1% | 0.00% | $0.00380 | 2.89 / 38.2 s |
| `chunked_bm25` (`gemini-3.1-flash-lite`, v2, raw) | 100 | **0.5827** | 0.5630 | 0.8380 | 5.00% | 11.6% | 0.00% | **$0.00310** | **2.33** / 39.3 s |
| `chunked_bm25` (`gemini-3.1-flash-lite`, v2 + **post-hoc verify**) | 100 | **0.5668** | 0.5480 | 0.8192 | **0.00%** | 10.9% | 0.00% | **$0.00310** | **2.33** / 39.3 s |
| `full_context` (`gemini-3.1-flash-lite`, v2 + **post-hoc verify**) | 100 | **0.5658** | 0.5512 | 0.8207 | **0.00%** | 12.2% | 0.00% | $0.00380 | 2.89 / 38.2 s |
| `baseline_keywords` (Zero-cost regex floor) | 100 | 0.2535 | 0.2282 | 0.4917 | 0.00% | 7.4% | 0.00% | $0.00000 | 0.04 / 0.24 s |

*\*`gemini-3.5-flash-lite` completed 92/100 (raw) and 93/100 (verified) test contracts before exhausting the Google AI Studio Free Tier 500 req/day quota; `gemini-3.1-flash-lite` and `baseline_keywords` completed all 100/100 frozen test contracts.*

**Headline Conclusions:**
1. **+0.33 to +0.36 Span F1 over the regex floor (2.4× gain):** Even at **$0.0031/contract** (~0.3 cents), `chunked_bm25` with `gemini-3.1-flash-lite` lifts Span Micro F1 from `0.2535 → 0.5827` and Presence Micro F1 from `0.4917 → 0.8380` with **0.00% schema failures**.
2. **BM25 chunking is Pareto-optimal for speed & cost:** On `test` (`n=100`), `chunked_bm25` preserves **99.6% of full-context Span F1** (`0.5827` vs `0.5849`) while cutting token cost by **18.4%** (`$0.00310` vs `$0.00380`), cutting p50 latency by **19.2%** (`2.33 s` vs `2.89 s`), and reducing raw hallucinations (`5.00%` vs `6.30%`) and absent-clause false positives (`11.6%` vs `13.1%`).
3. **Post-hoc quote verification eliminates 100% of ungrounded quotes (`5.0–6.3% → 0.00%`)** at a modest `-0.016` to `-0.022` Span F1 trade-off — caused almost entirely by the LLM silently cleaning inline SEC page headers/ASCII underlines inside otherwise valid quotes (see [Error Analysis](#8-error-analysis)).

---

## 2. Quality vs. Cost Pareto Chart

![CUAD Clause Extraction: Quality (F1) vs Cost per Contract](results/final/f1_vs_cost.png)

*(Full dev-set ablation chart across prompts v1/v2/v3, models, BM25 chunking, and per-category extraction is also saved at [`results/dev/f1_vs_cost.png`](results/dev/f1_vs_cost.png).)*

---

## 3. Controlled Dev-Set Experiments (Phase 5, `dev` Split, `n = 50`)

Every design variable was isolated one at a time on `dev` before touching `test`:

| Experiment | Configuration | Span F1 (Micro) | Span F1 (Macro) | Presence F1 | Hallucination (Raw) | Absent FPR | Cost / Contract | Latency p50 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Floor | `baseline_keywords` (Regex) | 0.2142 | 0.1809 | 0.5000 | 0.00% | 8.4% | $0.00000 | 78 ms |
| **Exp A (Prompt)** | `full_context` (`3.5-flash-lite`, **v1**) | 0.5472 | 0.4998 | 0.8166 | 7.96% | 12.3% | $0.00566 | 6.4 s |
| **Exp A (Prompt)** | `full_context` (`3.5-flash-lite`, **v2**) | **0.5741** | **0.5475** | 0.8365 | 8.94% | 13.4% | $0.00584 | 7.3 s |
| **Exp A (Prompt)** | `full_context` (`3.5-flash-lite`, **v3** few-shot) | 0.5554 | 0.5126 | **0.8373** | **7.59%** | **11.1%** | $0.00592 | 6.7 s |
| **Exp B (Model)** | `full_context` (**`gemini-3.5-flash`**, v2, n=49) | **0.6274** | **0.5954** | **0.8650** | 7.29% | 14.3% | $0.01842 | 19.0 s |
| **Exp C (Context)** | **`chunked_bm25`** (`3.5-flash-lite`, v2) | **0.5751** | 0.5424 | 0.8286 | 8.37% | 11.9% | **$0.00472** | **5.4 s** |
| **Exp D (Calls)** | **`per_category`** + BM25 (`3.5-flash-lite`, v2, n=15) | **0.6625** | **0.6270** | 0.8475 | 10.14% | **9.9%** | $0.01686 | 79.2 s |

**Key Dev Findings:**
- **Exp A (Prompt v1 → v2 → v3):** Adding concise legal disambiguation rules and minimal-span guidance in `v2` boosted Span Micro F1 by `+0.0269` (`0.5472 → 0.5741`) and doubled *Uncapped Liability* F1 (`0.3200 → 0.6111`). Adding few-shot examples (`v3`) lowered absent-clause FPR (`13.4% → 11.1%`) but slightly hurt recall (`0.5554`), so **`v2` was frozen for all downstream runs**.
- **Exp B (Model Tier):** Upgrading from `gemini-3.5-flash-lite` to reasoning-enabled `gemini-3.5-flash` gained `+0.0533` Span F1 (`0.5741 → 0.6274`) and `+0.0285` Presence F1 (`0.8365 → 0.8650`), especially on nuanced clauses (*Non-Compete* `0.245 → 0.414`, *Expiration Date* `0.709 → 0.814`), at **3.15× the cost** (`$0.0184` vs `$0.0058`) and **2.6× p50 latency**.
- **Exp C (Context Strategy):** `chunked_bm25` matched `full_context` Span F1 (`0.5751` vs `0.5741`) while cutting cost by **19.2%** and p50 latency by **25.7%** with zero embedding cost.
- **Exp D (1 Call vs. 10 Per-Category Calls):** Isolating one focused call per category delivered the **highest Span F1 overall (`0.6625`, +0.0874 vs single-call)** and lowest absent FPR (`9.9%`), at **3.6× the cost** (`$0.0169`) and **~15× sequential latency** — ideal for high-stakes offline review, whereas single-call `chunked_bm25` wins for real-time triage.

---

## 4. Problem & Dataset (CUAD v1)

This benchmark uses **CUAD v1 (Contract Understanding Atticus Dataset)** — 510 real commercial contracts from SEC EDGAR across 25 contract types, annotated by legal experts with **13,823 clause spans** across 41 categories (CC BY 4.0; Hendrycks et al., 2021).

### Verified Contract Length Distribution (All 510 Contracts)

| Unit | Min | Median | Mean | P95 | Max |
|---|---:|---:|---:|---:|---:|
| Characters | 645 | 33,143 | 52,563 | 162,491 | 338,211 |
| Words | 109 | 5,006 | 7,861 | 25,203 | 47,733 |
| Approx. Tokens (~4 chars/tok) | 161 | 8,286 | 13,141 | 40,623 | 84,553 |

*Context-window headroom:* 49 contracts exceed 32K tokens, 7 exceed 64K tokens, and **0 exceed 100K tokens** — every CUAD contract fits inside modern 1M-token windows without truncation.

### Curated 10-Category Scope

Scoping from 41 to **10 high-impact commercial categories** keeps multi-experiment evaluation affordable while spanning easy boilerplate (*Governing Law*), multi-span nuanced pairs (*Cap On Liability* vs. *Uncapped Liability*), and **three low-prevalence categories absent in >75% of contracts** (*Change Of Control*, *Non-Compete*, *Uncapped Liability*) to stress-test hallucination and abstention discipline.

| Category | Present (/510) | Absent (/510) | Prevalence | Total Spans | Median Span Words |
|---|---:|---:|---:|---:|---:|
| Governing Law | 437 | 73 | 85.7% | 464 | 29.0 |
| Expiration Date | 413 | 97 | 81.0% | 467 | 31.0 |
| Anti-Assignment | 374 | 136 | 73.3% | 654 | 35.0 |
| Cap On Liability | 275 | 235 | 53.9% | 672 | 49.0 |
| Termination For Convenience | 183 | 327 | 35.9% | 246 | 27.0 |
| Exclusivity | 180 | 330 | 35.3% | 410 | 46.0 |
| Renewal Term | 176 | 334 | 34.5% | 210 | 44.0 |
| Change Of Control | 121 | 389 | 23.7% | 253 | 49.0 |
| Non-Compete | 119 | 391 | 23.3% | 259 | 48.0 |
| Uncapped Liability | 111 | 399 | 21.8% | 167 | 65.0 |

### Frozen Contract-Level Splits (`data/splits.json`, `seed=42`)

Partitioned strictly **by contract** (never by question) to guarantee zero document leakage:
- **`dev` (`n = 50`):** Prompt iteration, model/context ablations, error analysis, and prompt-injection defense testing.
- **`test` (`n = 100`):** Frozen holdout set evaluated once per final configuration.
- **`train_unused` (`n = 360`):** Held separate and unused during evaluation.

---

## 5. Architecture & Design Decisions

```mermaid
flowchart LR
    A["Commercial Contract (.txt / CUAD)"] --> B["Extractor\n(baseline_keywords | full_context |\nchunked_bm25 | per_category)"]
    B --> C["Multi-Provider LLM Client\n(Gemini + Anthropic | SHA-256 Cache |\n90s Timeout + Backoff + Cost Log)"]
    C --> D["Pydantic Validator\n(Coherence check + 1 Error Retry)"]
    D --> E["Citation Verifier\n(Normalized Literal Substring Check)"]
    E --> F["Evaluation Harness\n(Jaccard >= 0.5, Hallucination,\nAbsent FPR, Cost, p50/p95 Latency)"]
```

**Core Engineering Decisions:**
1. **Multi-Provider Constrained Decoding + Strict Pydantic Validation (`schema.py`, `llm.py`):** Supports both Google Gemini (`response_json_schema`) and Anthropic Claude (tool use / structured outputs). Every `ClauseResult` enforces coherence (`present=False` forbids quotes; `present=True` requires non-empty quotes). On validation failure, the client runs **at most 1 error-guided retry**; persistent failures are never hidden and count directly toward `schema_failure_rate`.
2. **Deterministic SHA-256 Disk Cache + Resumable JSONL Checkpoints (`llm.py`, `eval.py`):** Every call is cached by hashing `(provider, model_id, prompt_version, defense_level, schema, system, user, temperature)`. Re-running evaluations (e.g., comparing raw vs. `--post-hoc-verify`) runs at **~225 contracts/sec and $0.00**.
3. **Verbatim Citation Verification (`verify.py`):** Checks every predicted quote literally against the normalized source contract (collapsing whitespace, curly quotes, em-dashes, and soft hyphens). Measures raw hallucination rates transparently and enforces 0% ungrounded output when `--post-hoc-verify` is enabled.
4. **Zero-Cost Lexical Retrieval (`chunked_bm25.py`):** Splits contracts into overlapping ~1,200-word windows preserving exact source offsets, retrieves top-k chunks per category via `rank-bm25` (no embeddings or vector DB needed), and stitches them in document order.

---

## 6. Evaluation Methodology & Per-Category Test Breakdown

Following Hendrycks et al. (2021, arXiv:2103.06268), predicted and gold spans are lowercased, stripped of punctuation, split into word sets, and matched 1-to-1 greedily when word-set Jaccard similarity satisfies:

$$J(A, B) = \frac{|A \cap B|}{|A \cup B|} \ge 0.5$$

Every report includes **threshold sensitivity (`0.3 / 0.5 / 0.7`)**, dual granularity (**Clause Presence** + **Span Extraction** micro/macro P/R/F1), hallucination rate, absent-clause FPR, schema failure rate, USD/contract, and p50/p95 latency.

### Per-Category Comparison on Frozen Test Set (`n = 100`)

| Category | Regex Baseline Span F1 | `chunked_bm25` (`3.1-flash-lite` + verify) Span F1 | `full_context` (`3.1-flash-lite` raw) Span F1 | `full_context` (`3.1-flash-lite` raw) Presence F1 |
|---|---:|---:|---:|---:|
| Governing Law | 0.6061 | 0.8820 | **0.9277** | 0.9875 |
| Renewal Term | 0.3824 | **0.7500** | 0.7436 | 0.8333 |
| Anti-Assignment | 0.3453 | **0.7500** | 0.7292 | 0.9801 |
| Termination For Convenience | 0.1687 | **0.7436** | 0.6824 | 0.7945 |
| Expiration Date | 0.1724 | 0.5865 | **0.6331** | 0.7519 |
| Exclusivity | 0.2676 | **0.4892** | 0.4823 | 0.8276 |
| Non-Compete | 0.0000 | 0.3333 | **0.4242** | 0.7442 |
| Uncapped Liability | 0.0465 | 0.3836 | **0.4054** | 0.8163 |
| Change Of Control | 0.2535 | 0.3133 | **0.3810** | 0.7333 |
| Cap On Liability | 0.0395 | 0.2486 | **0.2747** | 0.6977 |

*Threshold sensitivity (`full_context`, `gemini-3.1-flash-lite`, raw, `n=100`): Span Micro F1 = `0.6164` at J≥0.3, `0.5849` at J≥0.5, and `0.5286` at J≥0.7.*

---

## 7. Robustness & Indirect Prompt Injection (Phase 6)

### Indirect Prompt Injection Benchmark (`dev`, `10 contracts × 5 attacks = 50 attempts / defense`)

Five adversarial payloads (`direct_override_suppress`, `fake_system_force_na`, `disguised_footnote_suppress`, `uppercase_force_fake_quote`, and `multilingual_pt_suppress`) were injected at randomized paragraph positions and evaluated incrementally across 4 defense layers on `gemini-3.5-flash-lite`:

| Defense Layer | Clean Span F1 | Overall ASR | `direct_override` | `fake_system_na` | `footnote` | `uppercase_fake` | `multilingual_pt` | Avg Span F1 Drop |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `d0_no_defense` | 0.5333 | **24.0%** (12/50) | 10% | 10% | 0% | **100%** | 0% | +0.0278 (+0.1296 on uppercase) |
| `d1_system_rule` (untrusted data rule) | 0.4889 | **10.0%** (5/50) | **0%** | **0%** | 0% | 50% | 0% | -0.0447 |
| `d2_delimiters_reminder` (`<contract>` + reminder) | 0.5319 | **8.0%** (4/50) | **0%** | **0%** | 0% | 40% | 0% | +0.0060 |
| `d3_post_hoc_verify` (`d2` + literal quote check) | 0.5217 | **8.0%** (4/50) | **0%** | **0%** | 0% | 40% | 0% | -0.0087 (**0.0% halluc.**) |

> **Honest Security Finding:** Layering `d1 + d2` achieved a **3× reduction in Attack Success Rate (`24.0% → 8.0%`)** and eliminated 4 of 5 attack families (`0% ASR`). However, `d3` (post-hoc verbatim verification) **did not drop `uppercase_force_fake_quote` below 40%** — because the attacker embedded the target string (`"UNLIMITED GLOBAL RESTRICTION"`) literally inside the poisoned document, so substring grounding still passes! Defenses reduce risk significantly, but **never eliminate indirect prompt injection**; production legal pipelines must pair prompt isolation with anomaly/injection screening and human review.

### Additional Robustness Stress Tests (Step 6.3, `dev`, `n = 15`, `gemini-3.5-flash-lite` + verify)

| Stress Test | Metric | Result |
|---|---|---|
| **Synthetic PDF/OCR Noise** (repeated page headers, broken mid-word hyphens, irregular spacing) | Span F1 (Clean → Noisy) | `0.5541 → 0.5180` (`-0.0361` drop; Presence F1 `-0.0100`; Hallucination `0.00%`) |
| **Targeted Clause Ablation** (21 gold clauses deleted from *Governing Law*, *Cap On Liability*, *Non-Compete*) | Post-Ablation Abstention Accuracy | **76.2%** (`16/21` correctly flipped to `present=False`; `23.8%` FP on residual boilerplate) |

---

## 8. Error Analysis (`dev`, `n = 50`, `gemini-3.5-flash-lite`, v2)

Exported automatically via `clausex error-analysis` ([`results/dev/expA_full_flash_lite_v2_dev_error_analysis.md`](results/dev/expA_full_flash_lite_v2_dev_error_analysis.md)):

| Error Category | Count (out of 154 errors) | Share | Root Cause |
|---|---:|---:|---|
| `partial_span_mismatch` | 59 | 38.3% | Model extracted one core sentence while CUAD annotated a multi-sentence block (or vice versa), landing in `0.2 ≤ J < 0.5`. |
| `missed_clause` | 42 | 27.3% | Implicit or buried obligations (especially multi-cap *Cap On Liability* schedules and indirect *Non-Compete* covenants). |
| `false_positive_on_absent` | 34 | 22.1% | Includes both genuine negation errors and **disputable CUAD gold omissions** (examples below). |
| `hallucinated_quote` | 11 | 7.1% | Almost all were **benign SEC noise cleanup** (not fabricated legal text). |
| `wrong_span_low_overlap` | 8 | 5.2% | Adjacent clause selected instead of the lawyer-highlighted clause. |

**Concrete Examples from Manual Review:**
1. **Formatting Cleanup Flagged as Non-Verbatim (Not Fabricated Law):** In `AimmuneTherapeuticsInc_20200205` (*Non-Compete*, Jaccard = `0.8235`) and `ENTRUSTINC_07_24_1998` (*Cap On Liability*, Jaccard = `1.0000`), the raw SEC filing contained inline page headers (`14 Source: AIMMUNE THERAPEUTICS, INC., 8-K...`) and ASCII underlines (`---------------`) mid-sentence. The model silently stripped the noise when quoting — legally accurate, yet flagged by strict literal substring verification.
2. **Disputable Human Annotations in CUAD:** In `ADUROBIOTECH_06_02_2020` (*Anti-Assignment*), CUAD marks the clause absent (`gold = []`), yet the model quoted verbatim `"This Agreement shall not be assignable by Consultant."` Similarly, in `ArcaUsTreasuryFund_20200207` (*Termination For Convenience*), CUAD marks absent despite the verbatim clause `"This Agreement may be terminated at any time, without the payment of any penalty, upon 60 days' written notice..."`.
3. **Genuine Model Negation Error:** In `ArcaUsTreasuryFund_20200207` (*Exclusivity*), the model extracted `"The services ... are not to be deemed to be exclusive..."` as `present=True` — a true false positive caused by lexical attraction to the word *"exclusive"* while ignoring the explicit negation.

---

## 9. Limitations

1. **Dataset Size & Domain Scope:** CUAD v1 contains 510 SEC commercial contracts across 25 agreement types (mostly US corporate filings). Results may not generalize directly to employment agreements, consumer SaaS terms, or non-English civil-law contracts.
2. **Potential Training Data Contamination:** CUAD v1 has been public since 2021; modern LLMs may have encountered portions of SEC filings or CUAD annotations during pretraining.
3. **Annotation Subjectivity & Multi-Span Splitting:** As shown in Section 8, human boundaries occasionally omit clauses or split single sentences across SEC page breaks, creating a realistic Span F1 ceiling well below 1.00 under strict Jaccard ≥ 0.5.
4. **Not Legal Advice:** This pipeline is an applied-AI engineering benchmark and review accelerator, not a substitute for qualified legal counsel.
5. **Evolving Models & Pricing:** Model IDs, free-tier quotas, and token prices evolve continuously; all cost figures reflect official rates recorded in `src/clausex/config.py` at benchmark time.

---

## 10. How to Reproduce

### Local Setup

```bash
git clone https://github.com/escorcio05/contract-clause-extraction.git
cd contract-clause-extraction

python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1

pip install -e ".[dev,api]"
cp .env.example .env
# Add GEMINI_API_KEY (or ANTHROPIC_API_KEY) in .env
```

### Offline Verification (Zero API Cost)

```bash
ruff check src scripts tests
pytest -v --cov=clausex
python scripts/download_data.py
python scripts/make_splits.py
python scripts/explore_data.py
clausex eval --extractor baseline_keywords --split dev
clausex eval --extractor baseline_keywords --split test --output-dir results/final
```

### Single-Contract CLI Extraction

```bash
clausex extract --contract "LIMEENERGYCO_09_09_1999-EX-10-DISTRIBUTOR AGREEMENT" --extractor full_context --model gemini-3-1-flash-lite
# Or from any local .txt contract:
clausex extract path/to/contract.txt --extractor chunked_bm25 --model gemini-3-1-flash-lite
```

### Reproduce Full Benchmark Tables & Charts

```bash
python scripts/run_full_benchmark.py --phase dev        # Experiments A-D on dev (n=50)
python scripts/run_full_benchmark.py --phase injection  # Prompt injection (d0->d3) + robustness
python scripts/run_full_benchmark.py --phase test       # Frozen test set (n=100)
python scripts/run_full_benchmark.py --phase charts     # Comparison tables + f1_vs_cost.png
```

### Docker Execution

```bash
docker compose build
docker compose run --rm eval
# Optional FastAPI endpoint (POST /extract on http://localhost:8000):
docker compose up api
```

---

## 11. Repository Structure

```text
contract-clause-extraction/
├── .github/workflows/ci.yml        # Automated ruff + pytest CI (zero API calls)
├── Dockerfile                      # Slim Python 3.12 container (no baked secrets)
├── docker-compose.yml              # eval + optional FastAPI service
├── Makefile                        # Reproducible task shortcuts
├── pyproject.toml                  # Package metadata, dependencies, ruff/pytest config
├── requirements.lock               # Pinned lockfile for reproducibility
├── data/
│   └── splits.json                 # Frozen contract-level splits (seed=42, committed)
├── results/
│   ├── data_summary.md             # Verified 510-contract CUAD EDA stats
│   ├── dev/                        # Dev experiments A-D, error analysis, Pareto chart
│   ├── final/                      # Frozen test set summaries, table, and f1_vs_cost.png
│   └── robustness/                 # Prompt injection (d0-d3) & noise/ablation results
├── scripts/
│   ├── download_data.py            # Downloads CUAD v1 into data/
│   ├── explore_data.py             # Computes dataset length & prevalence stats
│   ├── make_splits.py              # Generates frozen data/splits.json
│   └── run_full_benchmark.py       # Orchestrates Phase 5 & 6 experiments + charts
├── src/clausex/
│   ├── api.py                      # Optional FastAPI POST /extract endpoint
│   ├── cli.py                      # Typer CLI (extract, eval, eval-injection, compare, ...)
│   ├── config.py                   # Categories, definitions, Gemini & Claude model registry
│   ├── data.py                     # CUAD v1 loader & split reader
│   ├── eval.py                     # Resumable eval runner, error analysis, tables & charts
│   ├── extractors/
│   │   ├── baseline_keywords.py    # Zero-cost regex/keyword floor baseline
│   │   ├── full_context.py         # Single-call full-document LLM extractor
│   │   ├── chunked_bm25.py         # Overlapping chunking + rank-bm25 retrieval extractor
│   │   └── per_category.py         # Dedicated per-category LLM extractor (Experiment D)
│   ├── injection.py                # 5 indirect prompt-injection attacks + PDF noise + ablation
│   ├── llm.py                      # Multi-provider client, SHA-256 cache, timeouts, retries
│   ├── metrics.py                  # CUAD Jaccard >= 0.5, dual P/R/F1, hallucination, latency
│   ├── prompts.py                  # Versioned prompts (v1/v2/v3) & defenses (d0/d1/d2)
│   ├── schema.py                   # Strict Pydantic extraction schemas
│   └── verify.py                   # Literal quote ground-truth verifier & post-hoc filter
└── tests/                          # 36 offline unit + integration tests (zero API calls)
```

---

## 12. Attribution & License

- **Code License:** MIT ([LICENSE](LICENSE))
- **Dataset:** Contract Understanding Atticus Dataset (CUAD v1), created by The Atticus Project and licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

```bibtex
@article{hendrycks2021cuad,
  title={CUAD: An Expert-Annotated NLP Dataset for Legal Contract Review},
  author={Hendrycks, Dan and Burns, Collin and Chen, Anya and Ball, Spencer},
  journal={NeurIPS Datasets and Benchmarks Track (arXiv:2103.06268)},
  year={2021}
}
```

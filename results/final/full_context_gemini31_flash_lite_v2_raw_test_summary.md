# Evaluation Report — `full_context_gemini31_flash_lite_v2_raw_test` (test split)

## Headline Metrics

| Metric | Value |
|---|---:|
| Contracts evaluated | 100 / 100 (skipped: 0) |
| **Span Micro F1** (Jaccard >= 0.5) | **0.5849** (P=0.7416, R=0.4829) |
| **Span Macro F1** (Jaccard >= 0.5) | **0.5684** (P=0.6985, R=0.5061) |
| **Presence Micro F1** | **0.8446** (P=0.8446, R=0.8446) |
| **Presence Macro F1** | **0.8166** (P=0.8113, R=0.8654) |
| Hallucination rate | 6.30% (30/476 quotes) |
| Absent-clause FP rate | 13.08% (71/543) |
| Schema failure rate | 0.00% (0/100) |
| Cost per contract | $0.00380 (total: $0.3800) |
| Latency p50 / p95 | 2885.8 ms / 38184.7 ms |

## Per-Category Breakdown

| Category | Presence F1 | Span P | Span R | Span F1 | Absent FPR | Hallucination |
|---|---:|---:|---:|---:|---:|---:|
| Governing Law | 0.9875 | 0.9625 | 0.8953 | 0.9277 | 5.0% | 5.0% |
| Expiration Date | 0.7519 | 0.8627 | 0.5000 | 0.6331 | 5.6% | 5.9% |
| Anti-Assignment | 0.9801 | 0.8750 | 0.6250 | 0.7292 | 8.0% | 5.0% |
| Cap On Liability | 0.6977 | 0.7576 | 0.1678 | 0.2747 | 4.3% | 15.2% |
| Termination For Convenience | 0.7945 | 0.6304 | 0.7436 | 0.6824 | 20.0% | 8.7% |
| Exclusivity | 0.8276 | 0.6071 | 0.4000 | 0.4823 | 23.4% | 3.6% |
| Renewal Term | 0.8333 | 0.8056 | 0.6905 | 0.7436 | 9.4% | 0.0% |
| Change Of Control | 0.7333 | 0.4211 | 0.3478 | 0.3810 | 20.5% | 5.3% |
| Non-Compete | 0.7442 | 0.6087 | 0.3256 | 0.4242 | 7.6% | 13.0% |
| Uncapped Liability | 0.8163 | 0.4545 | 0.3659 | 0.4054 | 10.1% | 9.1% |

## Jaccard Threshold Sensitivity

| Jaccard Threshold | Span Micro P | Span Micro R | Span Micro F1 | Span Macro F1 |
|---:|---:|---:|---:|---:|
| >= 0.3 | 0.7815 | 0.5089 | 0.6164 | 0.6008 |
| >= 0.5 | 0.7416 | 0.4829 | 0.5849 | 0.5684 |
| >= 0.7 | 0.6702 | 0.4364 | 0.5286 | 0.5089 |

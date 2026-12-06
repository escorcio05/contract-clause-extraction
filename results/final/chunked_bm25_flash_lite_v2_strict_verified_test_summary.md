# Evaluation Report — `chunked_bm25_flash_lite_v2_strict_verified_test` (test split)

## Headline Metrics

| Metric | Value |
|---|---:|
| Contracts evaluated | 100 / 100 (skipped: 0) |
| **Span Micro F1** (Jaccard >= 0.5) | **0.5836** (P=0.8034, R=0.4583) |
| **Span Macro F1** (Jaccard >= 0.5) | **0.5551** (P=0.7510, R=0.4761) |
| **Presence Micro F1** | **0.8190** (P=0.8716, R=0.7724) |
| **Presence Macro F1** | **0.7721** (P=0.8363, R=0.7595) |
| Hallucination rate | 0.00% (0/417 quotes) |
| Absent-clause FP rate | 9.58% (52/543) |
| Schema failure rate | 0.00% (0/100) |
| Cost per contract | $0.00418 (total: $0.4177) |
| Latency p50 / p95 | 4846.9 ms / 40337.3 ms |

## Per-Category Breakdown

| Category | Presence F1 | Span P | Span R | Span F1 | Absent FPR | Hallucination |
|---|---:|---:|---:|---:|---:|---:|
| Governing Law | 0.9677 | 0.9867 | 0.8605 | 0.9193 | 0.0% | 0.0% |
| Expiration Date | 0.7794 | 0.9630 | 0.5909 | 0.7324 | 5.6% | 0.0% |
| Anti-Assignment | 0.9524 | 0.9452 | 0.6161 | 0.7459 | 8.0% | 0.0% |
| Cap On Liability | 0.5974 | 0.8333 | 0.1342 | 0.2312 | 0.0% | 0.0% |
| Termination For Convenience | 0.8116 | 0.6744 | 0.7436 | 0.7073 | 15.7% | 0.0% |
| Exclusivity | 0.7949 | 0.6136 | 0.3176 | 0.4186 | 17.2% | 0.0% |
| Renewal Term | 0.8169 | 0.8286 | 0.6905 | 0.7532 | 9.4% | 0.0% |
| Change Of Control | 0.7407 | 0.4375 | 0.3043 | 0.3590 | 15.4% | 0.0% |
| Non-Compete | 0.5625 | 0.7273 | 0.1860 | 0.2963 | 2.5% | 0.0% |
| Uncapped Liability | 0.6977 | 0.5000 | 0.3171 | 0.3881 | 8.9% | 0.0% |

## Jaccard Threshold Sensitivity

| Jaccard Threshold | Span Micro P | Span Micro R | Span Micro F1 | Span Macro F1 |
|---:|---:|---:|---:|---:|
| >= 0.3 | 0.8225 | 0.4692 | 0.5976 | 0.5673 |
| >= 0.5 | 0.8034 | 0.4583 | 0.5836 | 0.5551 |
| >= 0.7 | 0.7578 | 0.4323 | 0.5505 | 0.5202 |

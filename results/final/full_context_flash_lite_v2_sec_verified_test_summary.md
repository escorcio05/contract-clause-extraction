# Evaluation Report — `full_context_flash_lite_v2_sec_verified_test` (test split)

## Headline Metrics

| Metric | Value |
|---|---:|
| Contracts evaluated | 100 / 100 (skipped: 0) |
| **Span Micro F1** (Jaccard >= 0.5) | **0.5964** (P=0.7982, R=0.4761) |
| **Span Macro F1** (Jaccard >= 0.5) | **0.5679** (P=0.7403, R=0.4955) |
| **Presence Micro F1** | **0.8381** (P=0.8685, R=0.8096) |
| **Presence Macro F1** | **0.7941** (P=0.8322, R=0.8021) |
| Hallucination rate | 3.21% (14/436 quotes) |
| Absent-clause FP rate | 10.31% (56/543) |
| Schema failure rate | 0.00% (0/100) |
| Cost per contract | $0.00504 (total: $0.5041) |
| Latency p50 / p95 | 3845.6 ms / 46927.1 ms |

## Per-Category Breakdown

| Category | Presence F1 | Span P | Span R | Span F1 | Absent FPR | Hallucination |
|---|---:|---:|---:|---:|---:|---:|
| Governing Law | 0.9937 | 0.9873 | 0.9070 | 0.9455 | 0.0% | 3.8% |
| Expiration Date | 0.7971 | 0.9464 | 0.6023 | 0.7361 | 5.6% | 3.6% |
| Anti-Assignment | 0.9605 | 0.9114 | 0.6429 | 0.7539 | 16.0% | 5.1% |
| Cap On Liability | 0.5974 | 0.8261 | 0.1275 | 0.2209 | 0.0% | 8.7% |
| Termination For Convenience | 0.8060 | 0.7000 | 0.7179 | 0.7089 | 14.3% | 0.0% |
| Exclusivity | 0.7848 | 0.6444 | 0.3412 | 0.4462 | 18.8% | 0.0% |
| Renewal Term | 0.8919 | 0.8684 | 0.7857 | 0.8250 | 7.8% | 0.0% |
| Change Of Control | 0.7857 | 0.4118 | 0.3043 | 0.3500 | 15.4% | 2.9% |
| Non-Compete | 0.6286 | 0.6429 | 0.2093 | 0.3158 | 3.8% | 0.0% |
| Uncapped Liability | 0.6957 | 0.4643 | 0.3171 | 0.3768 | 11.4% | 7.1% |

## Jaccard Threshold Sensitivity

| Jaccard Threshold | Span Micro P | Span Micro R | Span Micro F1 | Span Macro F1 |
|---:|---:|---:|---:|---:|
| >= 0.3 | 0.8188 | 0.4884 | 0.6118 | 0.5851 |
| >= 0.5 | 0.7982 | 0.4761 | 0.5964 | 0.5679 |
| >= 0.7 | 0.7592 | 0.4528 | 0.5673 | 0.5415 |

# Evaluation Report — `expD_per_category_flash_lite_v2_dev15` (dev split)

## Headline Metrics

| Metric | Value |
|---|---:|
| Contracts evaluated | 15 / 15 (skipped: 0) |
| **Span Micro F1** (Jaccard >= 0.5) | **0.6625** (P=0.7681, R=0.5824) |
| **Span Macro F1** (Jaccard >= 0.5) | **0.6270** (P=0.7255, R=0.6523) |
| **Presence Micro F1** | **0.8475** (P=0.8475, R=0.8475) |
| **Presence Macro F1** | **0.7949** (P=0.8192, R=0.8477) |
| Hallucination rate | 10.14% (7/69 quotes) |
| Absent-clause FP rate | 9.89% (9/91) |
| Schema failure rate | 0.00% (0/15) |
| Cost per contract | $0.01686 (total: $0.2529) |
| Latency p50 / p95 | 79236.1 ms / 281555.3 ms |

## Per-Category Breakdown

| Category | Presence F1 | Span P | Span R | Span F1 | Absent FPR | Hallucination |
|---|---:|---:|---:|---:|---:|---:|
| Governing Law | 1.0000 | 1.0000 | 0.9286 | 0.9630 | 0.0% | 7.7% |
| Expiration Date | 0.8421 | 0.8750 | 0.5833 | 0.7000 | 0.0% | 12.5% |
| Anti-Assignment | 0.9524 | 0.9231 | 0.8571 | 0.8889 | 20.0% | 7.7% |
| Cap On Liability | 0.6667 | 0.6667 | 0.1250 | 0.2105 | 0.0% | 33.3% |
| Termination For Convenience | 0.8333 | 0.8571 | 0.5455 | 0.6667 | 11.1% | 0.0% |
| Exclusivity | 0.5714 | 0.5000 | 0.4000 | 0.4444 | 16.7% | 12.5% |
| Renewal Term | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0% | 0.0% |
| Change Of Control | 0.3333 | 0.1667 | 1.0000 | 0.2857 | 28.6% | 16.7% |
| Non-Compete | 1.0000 | 0.6667 | 0.3333 | 0.4444 | 0.0% | 33.3% |
| Uncapped Liability | 0.7500 | 0.6000 | 0.7500 | 0.6667 | 9.1% | 0.0% |

## Jaccard Threshold Sensitivity

| Jaccard Threshold | Span Micro P | Span Micro R | Span Micro F1 | Span Macro F1 |
|---:|---:|---:|---:|---:|
| >= 0.3 | 0.7971 | 0.6044 | 0.6875 | 0.6593 |
| >= 0.5 | 0.7681 | 0.5824 | 0.6625 | 0.6270 |
| >= 0.7 | 0.6957 | 0.5275 | 0.6000 | 0.5800 |

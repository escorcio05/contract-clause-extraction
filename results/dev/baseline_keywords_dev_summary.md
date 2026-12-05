# Evaluation Report — `baseline_keywords_dev` (dev split)

## Headline Metrics

| Metric | Value |
|---|---:|
| Contracts evaluated | 50 / 50 (skipped: 0) |
| **Span Micro F1** (Jaccard >= 0.5) | **0.2142** (P=0.3882, R=0.1479) |
| **Span Macro F1** (Jaccard >= 0.5) | **0.1809** (P=0.3923, R=0.1394) |
| **Presence Micro F1** | **0.5000** (P=0.7982, R=0.3640) |
| **Presence Macro F1** | **0.4421** (P=0.7483, R=0.3769) |
| Hallucination rate | 0.00% (0/152 quotes) |
| Absent-clause FP rate | 8.43% (22/261) |
| Schema failure rate | 0.00% (0/50) |
| Cost per contract | $0.00000 (total: $0.0000) |
| Latency p50 / p95 | 78.0 ms / 253.8 ms |

## Per-Category Breakdown

| Category | Presence F1 | Span P | Span R | Span F1 | Absent FPR | Hallucination |
|---|---:|---:|---:|---:|---:|---:|
| Governing Law | 0.7246 | 0.8571 | 0.5106 | 0.6400 | 0.0% | 0.0% |
| Expiration Date | 0.4444 | 0.4706 | 0.1633 | 0.2424 | 11.1% | 0.0% |
| Anti-Assignment | 0.3556 | 0.6667 | 0.0896 | 0.1579 | 0.0% | 0.0% |
| Cap On Liability | 0.0690 | 1.0000 | 0.0208 | 0.0408 | 0.0% | 0.0% |
| Termination For Convenience | 0.7429 | 0.1923 | 0.1613 | 0.1754 | 9.7% | 0.0% |
| Exclusivity | 0.6341 | 0.2564 | 0.1961 | 0.2222 | 35.3% | 0.0% |
| Renewal Term | 0.5882 | 0.3750 | 0.1875 | 0.2500 | 2.6% | 0.0% |
| Change Of Control | 0.6400 | 0.1053 | 0.0645 | 0.0800 | 8.3% | 0.0% |
| Non-Compete | 0.2222 | 0.0000 | 0.0000 | 0.0000 | 2.9% | 0.0% |
| Uncapped Liability | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 2.8% | 0.0% |

## Jaccard Threshold Sensitivity

| Jaccard Threshold | Span Micro P | Span Micro R | Span Micro F1 | Span Macro F1 |
|---:|---:|---:|---:|---:|
| >= 0.3 | 0.4408 | 0.1679 | 0.2432 | 0.2031 |
| >= 0.5 | 0.3882 | 0.1479 | 0.2142 | 0.1809 |
| >= 0.7 | 0.3816 | 0.1454 | 0.2105 | 0.1774 |

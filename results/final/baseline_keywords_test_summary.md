# Evaluation Report — `baseline_keywords_test` (test split)

## Headline Metrics

| Metric | Value |
|---|---:|
| Contracts evaluated | 100 / 100 (skipped: 0) |
| **Span Micro F1** (Jaccard >= 0.5) | **0.2535** (P=0.4791, R=0.1724) |
| **Span Macro F1** (Jaccard >= 0.5) | **0.2282** (P=0.4968, R=0.1746) |
| **Presence Micro F1** | **0.4917** (P=0.8020, R=0.3545) |
| **Presence Macro F1** | **0.4455** (P=0.8119, R=0.3571) |
| Hallucination rate | 0.00% (0/263 quotes) |
| Absent-clause FP rate | 7.37% (40/543) |
| Schema failure rate | 0.00% (0/100) |
| Cost per contract | $0.00000 (total: $0.0000) |
| Latency p50 / p95 | 41.5 ms / 237.1 ms |

## Per-Category Breakdown

| Category | Presence F1 | Span P | Span R | Span F1 | Absent FPR | Hallucination |
|---|---:|---:|---:|---:|---:|---:|
| Governing Law | 0.6992 | 0.8696 | 0.4651 | 0.6061 | 0.0% | 0.0% |
| Expiration Date | 0.4000 | 0.3571 | 0.1136 | 0.1724 | 11.1% | 0.0% |
| Anti-Assignment | 0.4848 | 0.8889 | 0.2143 | 0.3453 | 0.0% | 0.0% |
| Cap On Liability | 0.1053 | 1.0000 | 0.0201 | 0.0395 | 0.0% | 0.0% |
| Termination For Convenience | 0.4918 | 0.1591 | 0.1795 | 0.1687 | 22.9% | 0.0% |
| Exclusivity | 0.6111 | 0.3333 | 0.2235 | 0.2676 | 21.9% | 0.0% |
| Renewal Term | 0.5556 | 0.5000 | 0.3095 | 0.3824 | 4.7% | 0.0% |
| Change Of Control | 0.7000 | 0.3600 | 0.1957 | 0.2535 | 5.1% | 0.0% |
| Non-Compete | 0.3200 | 0.0000 | 0.0000 | 0.0000 | 0.0% | 0.0% |
| Uncapped Liability | 0.0870 | 0.5000 | 0.0244 | 0.0465 | 1.3% | 0.0% |

## Jaccard Threshold Sensitivity

| Jaccard Threshold | Span Micro P | Span Micro R | Span Micro F1 | Span Macro F1 |
|---:|---:|---:|---:|---:|
| >= 0.3 | 0.4867 | 0.1751 | 0.2575 | 0.2312 |
| >= 0.5 | 0.4791 | 0.1724 | 0.2535 | 0.2282 |
| >= 0.7 | 0.4639 | 0.1669 | 0.2455 | 0.2208 |

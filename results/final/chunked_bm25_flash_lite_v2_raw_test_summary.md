# Evaluation Report — `chunked_bm25_flash_lite_v2_raw_test` (test split)

## Headline Metrics

| Metric | Value |
|---|---:|
| Contracts evaluated | 100 / 100 (skipped: 0) |
| **Span Micro F1** (Jaccard >= 0.5) | **0.6026** (P=0.7973, R=0.4843) |
| **Span Macro F1** (Jaccard >= 0.5) | **0.5751** (P=0.7514, R=0.5027) |
| **Presence Micro F1** | **0.8446** (P=0.8701, R=0.8206) |
| **Presence Macro F1** | **0.8026** (P=0.8377, R=0.8143) |
| Hallucination rate | 6.08% (27/444 quotes) |
| Absent-clause FP rate | 10.31% (56/543) |
| Schema failure rate | 0.00% (0/100) |
| Cost per contract | $0.00418 (total: $0.4177) |
| Latency p50 / p95 | 4846.9 ms / 40337.3 ms |

## Per-Category Breakdown

| Category | Presence F1 | Span P | Span R | Span F1 | Absent FPR | Hallucination |
|---|---:|---:|---:|---:|---:|---:|
| Governing Law | 0.9937 | 0.9873 | 0.9070 | 0.9455 | 0.0% | 5.1% |
| Expiration Date | 0.7971 | 0.9643 | 0.6136 | 0.7500 | 5.6% | 3.6% |
| Anti-Assignment | 0.9801 | 0.9481 | 0.6518 | 0.7725 | 8.0% | 5.2% |
| Cap On Liability | 0.6500 | 0.8519 | 0.1544 | 0.2614 | 0.0% | 11.1% |
| Termination For Convenience | 0.7887 | 0.6444 | 0.7436 | 0.6905 | 18.6% | 4.4% |
| Exclusivity | 0.8250 | 0.5870 | 0.3176 | 0.4122 | 17.2% | 4.3% |
| Renewal Term | 0.8333 | 0.8333 | 0.7143 | 0.7692 | 9.4% | 2.8% |
| Change Of Control | 0.7719 | 0.4286 | 0.3261 | 0.3704 | 16.7% | 8.6% |
| Non-Compete | 0.6471 | 0.7692 | 0.2326 | 0.3571 | 2.5% | 15.4% |
| Uncapped Liability | 0.7391 | 0.5000 | 0.3659 | 0.4225 | 10.1% | 13.3% |

## Jaccard Threshold Sensitivity

| Jaccard Threshold | Span Micro P | Span Micro R | Span Micro F1 | Span Macro F1 |
|---:|---:|---:|---:|---:|
| >= 0.3 | 0.8176 | 0.4966 | 0.6179 | 0.5897 |
| >= 0.5 | 0.7973 | 0.4843 | 0.6026 | 0.5751 |
| >= 0.7 | 0.7432 | 0.4514 | 0.5617 | 0.5316 |

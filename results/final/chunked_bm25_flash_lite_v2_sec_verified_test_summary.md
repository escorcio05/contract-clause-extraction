# Evaluation Report — `chunked_bm25_flash_lite_v2_sec_verified_test` (test split)

## Headline Metrics

| Metric | Value |
|---|---:|
| Contracts evaluated | 100 / 100 (skipped: 0) |
| **Span Micro F1** (Jaccard >= 0.5) | **0.5931** (P=0.8019, R=0.4706) |
| **Span Macro F1** (Jaccard >= 0.5) | **0.5601** (P=0.7471, R=0.4849) |
| **Presence Micro F1** | **0.8316** (P=0.8726, R=0.7943) |
| **Presence Macro F1** | **0.7802** (P=0.8347, R=0.7762) |
| Hallucination rate | 2.80% (12/429 quotes) |
| Absent-clause FP rate | 9.76% (53/543) |
| Schema failure rate | 0.00% (0/100) |
| Cost per contract | $0.00418 (total: $0.4177) |
| Latency p50 / p95 | 4846.9 ms / 40337.3 ms |

## Per-Category Breakdown

| Category | Presence F1 | Span P | Span R | Span F1 | Absent FPR | Hallucination |
|---|---:|---:|---:|---:|---:|---:|
| Governing Law | 0.9873 | 0.9872 | 0.8953 | 0.9390 | 0.0% | 3.9% |
| Expiration Date | 0.7883 | 0.9636 | 0.6023 | 0.7413 | 5.6% | 1.8% |
| Anti-Assignment | 0.9801 | 0.9481 | 0.6518 | 0.7725 | 8.0% | 5.2% |
| Cap On Liability | 0.6154 | 0.8400 | 0.1409 | 0.2414 | 0.0% | 4.0% |
| Termination For Convenience | 0.8116 | 0.6744 | 0.7436 | 0.7073 | 15.7% | 0.0% |
| Exclusivity | 0.7949 | 0.6136 | 0.3176 | 0.4186 | 17.2% | 0.0% |
| Renewal Term | 0.8169 | 0.8286 | 0.6905 | 0.7532 | 9.4% | 0.0% |
| Change Of Control | 0.7636 | 0.4242 | 0.3043 | 0.3544 | 15.4% | 3.0% |
| Non-Compete | 0.5625 | 0.7273 | 0.1860 | 0.2963 | 2.5% | 0.0% |
| Uncapped Liability | 0.6818 | 0.4643 | 0.3171 | 0.3768 | 10.1% | 7.1% |

## Jaccard Threshold Sensitivity

| Jaccard Threshold | Span Micro P | Span Micro R | Span Micro F1 | Span Macro F1 |
|---:|---:|---:|---:|---:|
| >= 0.3 | 0.8228 | 0.4829 | 0.6086 | 0.5750 |
| >= 0.5 | 0.8019 | 0.4706 | 0.5931 | 0.5601 |
| >= 0.7 | 0.7552 | 0.4432 | 0.5586 | 0.5243 |

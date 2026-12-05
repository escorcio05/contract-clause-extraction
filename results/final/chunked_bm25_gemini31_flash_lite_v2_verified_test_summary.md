# Evaluation Report — `chunked_bm25_gemini31_flash_lite_v2_verified_test` (test split)

## Headline Metrics

| Metric | Value |
|---|---:|
| Contracts evaluated | 100 / 100 (skipped: 0) |
| **Span Micro F1** (Jaccard >= 0.5) | **0.5668** (P=0.7574, R=0.4528) |
| **Span Macro F1** (Jaccard >= 0.5) | **0.5480** (P=0.7097, R=0.4747) |
| **Presence Micro F1** | **0.8192** (P=0.8585, R=0.7834) |
| **Presence Macro F1** | **0.7919** (P=0.8272, R=0.8053) |
| Hallucination rate | 0.00% (0/437 quotes) |
| Absent-clause FP rate | 10.87% (59/543) |
| Schema failure rate | 0.00% (0/100) |
| Cost per contract | $0.00310 (total: $0.3095) |
| Latency p50 / p95 | 2331.2 ms / 39324.3 ms |

## Per-Category Breakdown

| Category | Presence F1 | Span P | Span R | Span F1 | Absent FPR | Hallucination |
|---|---:|---:|---:|---:|---:|---:|
| Governing Law | 0.9548 | 0.9467 | 0.8256 | 0.8820 | 5.0% | 0.0% |
| Expiration Date | 0.6929 | 0.8667 | 0.4432 | 0.5865 | 5.6% | 0.0% |
| Anti-Assignment | 0.9517 | 0.9583 | 0.6161 | 0.7500 | 4.0% | 0.0% |
| Cap On Liability | 0.6420 | 0.7857 | 0.1477 | 0.2486 | 2.2% | 0.0% |
| Termination For Convenience | 0.8485 | 0.7436 | 0.7436 | 0.7436 | 11.4% | 0.0% |
| Exclusivity | 0.8148 | 0.6296 | 0.4000 | 0.4892 | 18.8% | 0.0% |
| Renewal Term | 0.8378 | 0.7895 | 0.7143 | 0.7500 | 10.9% | 0.0% |
| Change Of Control | 0.7119 | 0.3514 | 0.2826 | 0.3133 | 20.5% | 0.0% |
| Non-Compete | 0.6486 | 0.5882 | 0.2326 | 0.3333 | 5.1% | 0.0% |
| Uncapped Liability | 0.8163 | 0.4375 | 0.3415 | 0.3836 | 10.1% | 0.0% |

## Jaccard Threshold Sensitivity

| Jaccard Threshold | Span Micro P | Span Micro R | Span Micro F1 | Span Macro F1 |
|---:|---:|---:|---:|---:|
| >= 0.3 | 0.8009 | 0.4788 | 0.5993 | 0.5811 |
| >= 0.5 | 0.7574 | 0.4528 | 0.5668 | 0.5480 |
| >= 0.7 | 0.6888 | 0.4118 | 0.5154 | 0.4965 |

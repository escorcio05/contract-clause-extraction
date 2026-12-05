# Evaluation Report — `chunked_bm25_gemini31_flash_lite_v2_raw_test` (test split)

## Headline Metrics

| Metric | Value |
|---|---:|
| Contracts evaluated | 100 / 100 (skipped: 0) |
| **Span Micro F1** (Jaccard >= 0.5) | **0.5827** (P=0.7543, R=0.4747) |
| **Span Macro F1** (Jaccard >= 0.5) | **0.5630** (P=0.7101, R=0.4960) |
| **Presence Micro F1** | **0.8380** (P=0.8562, R=0.8206) |
| **Presence Macro F1** | **0.8111** (P=0.8249, R=0.8433) |
| Hallucination rate | 5.00% (23/460 quotes) |
| Absent-clause FP rate | 11.60% (63/543) |
| Schema failure rate | 0.00% (0/100) |
| Cost per contract | $0.00310 (total: $0.3095) |
| Latency p50 / p95 | 2331.2 ms / 39324.3 ms |

## Per-Category Breakdown

| Category | Presence F1 | Span P | Span R | Span F1 | Absent FPR | Hallucination |
|---|---:|---:|---:|---:|---:|---:|
| Governing Law | 0.9811 | 0.9494 | 0.8721 | 0.9091 | 5.0% | 5.1% |
| Expiration Date | 0.7132 | 0.8723 | 0.4659 | 0.6074 | 5.6% | 4.3% |
| Anti-Assignment | 0.9799 | 0.9605 | 0.6518 | 0.7766 | 4.0% | 5.3% |
| Cap On Liability | 0.6747 | 0.8000 | 0.1611 | 0.2682 | 2.2% | 6.7% |
| Termination For Convenience | 0.8116 | 0.6905 | 0.7436 | 0.7160 | 15.7% | 7.1% |
| Exclusivity | 0.8293 | 0.6182 | 0.4000 | 0.4857 | 18.8% | 1.8% |
| Renewal Term | 0.8378 | 0.7895 | 0.7143 | 0.7500 | 10.9% | 0.0% |
| Change Of Control | 0.7333 | 0.3421 | 0.2826 | 0.3095 | 20.5% | 2.6% |
| Non-Compete | 0.7500 | 0.6500 | 0.3023 | 0.4127 | 5.1% | 15.0% |
| Uncapped Liability | 0.8000 | 0.4286 | 0.3659 | 0.3947 | 11.4% | 8.6% |

## Jaccard Threshold Sensitivity

| Jaccard Threshold | Span Micro P | Span Micro R | Span Micro F1 | Span Macro F1 |
|---:|---:|---:|---:|---:|
| >= 0.3 | 0.7978 | 0.5021 | 0.6163 | 0.5981 |
| >= 0.5 | 0.7543 | 0.4747 | 0.5827 | 0.5630 |
| >= 0.7 | 0.6804 | 0.4282 | 0.5256 | 0.5044 |

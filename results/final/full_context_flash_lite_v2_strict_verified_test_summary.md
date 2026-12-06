# Evaluation Report — `full_context_flash_lite_v2_strict_verified_test` (test split)

## Headline Metrics

| Metric | Value |
|---|---:|
| Contracts evaluated | 100 / 100 (skipped: 0) |
| **Span Micro F1** (Jaccard >= 0.5) | **0.5828** (P=0.7962, R=0.4596) |
| **Span Macro F1** (Jaccard >= 0.5) | **0.5580** (P=0.7389, R=0.4824) |
| **Presence Micro F1** | **0.8216** (P=0.8665, R=0.7812) |
| **Presence Macro F1** | **0.7803** (P=0.8320, R=0.7776) |
| Hallucination rate | 0.00% (0/422 quotes) |
| Absent-clause FP rate | 10.13% (55/543) |
| Schema failure rate | 0.00% (0/100) |
| Cost per contract | $0.00504 (total: $0.5041) |
| Latency p50 / p95 | 3845.6 ms / 46927.1 ms |

## Per-Category Breakdown

| Category | Presence F1 | Span P | Span R | Span F1 | Absent FPR | Hallucination |
|---|---:|---:|---:|---:|---:|---:|
| Governing Law | 0.9744 | 0.9868 | 0.8721 | 0.9259 | 0.0% | 0.0% |
| Expiration Date | 0.7794 | 0.9444 | 0.5795 | 0.7183 | 5.6% | 0.0% |
| Anti-Assignment | 0.9324 | 0.9067 | 0.6071 | 0.7273 | 16.0% | 0.0% |
| Cap On Liability | 0.5600 | 0.8095 | 0.1141 | 0.2000 | 0.0% | 0.0% |
| Termination For Convenience | 0.8060 | 0.7000 | 0.7179 | 0.7089 | 14.3% | 0.0% |
| Exclusivity | 0.7848 | 0.6444 | 0.3412 | 0.4462 | 18.8% | 0.0% |
| Renewal Term | 0.8919 | 0.8684 | 0.7857 | 0.8250 | 7.8% | 0.0% |
| Change Of Control | 0.7636 | 0.4242 | 0.3043 | 0.3544 | 15.4% | 0.0% |
| Non-Compete | 0.6286 | 0.6429 | 0.2093 | 0.3158 | 3.8% | 0.0% |
| Uncapped Liability | 0.6818 | 0.4615 | 0.2927 | 0.3582 | 10.1% | 0.0% |

## Jaccard Threshold Sensitivity

| Jaccard Threshold | Span Micro P | Span Micro R | Span Micro F1 | Span Macro F1 |
|---:|---:|---:|---:|---:|
| >= 0.3 | 0.8175 | 0.4720 | 0.5984 | 0.5755 |
| >= 0.5 | 0.7962 | 0.4596 | 0.5828 | 0.5580 |
| >= 0.7 | 0.7583 | 0.4378 | 0.5551 | 0.5325 |

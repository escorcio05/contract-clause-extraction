# Evaluation Report — `full_context_gemini35_flash_lite_v2_raw_test92` (test split)

## Headline Metrics

| Metric | Value |
|---|---:|
| Contracts evaluated | 92 / 92 (skipped: 0) |
| **Span Micro F1** (Jaccard >= 0.5) | **0.6181** (P=0.8034, R=0.5022) |
| **Span Macro F1** (Jaccard >= 0.5) | **0.5948** (P=0.7541, R=0.5246) |
| **Presence Micro F1** | **0.8571** (P=0.8750, R=0.8400) |
| **Presence Macro F1** | **0.8247** (P=0.8441, R=0.8498) |
| Hallucination rate | 5.52% (23/417 quotes) |
| Absent-clause FP rate | 10.30% (51/495) |
| Schema failure rate | 0.00% (0/92) |
| Cost per contract | $0.00517 (total: $0.4752) |
| Latency p50 / p95 | 3875.6 ms / 46723.8 ms |

## Per-Category Breakdown

| Category | Presence F1 | Span P | Span R | Span F1 | Absent FPR | Hallucination |
|---|---:|---:|---:|---:|---:|---:|
| Governing Law | 1.0000 | 0.9865 | 0.9125 | 0.9481 | 0.0% | 4.0% |
| Expiration Date | 0.7937 | 0.9412 | 0.6076 | 0.7385 | 5.9% | 2.0% |
| Anti-Assignment | 0.9722 | 0.9200 | 0.6449 | 0.7582 | 14.3% | 5.3% |
| Cap On Liability | 0.6111 | 0.8182 | 0.1406 | 0.2400 | 0.0% | 13.6% |
| Termination For Convenience | 0.8000 | 0.6923 | 0.7297 | 0.7105 | 17.2% | 5.1% |
| Exclusivity | 0.8421 | 0.6364 | 0.3457 | 0.4480 | 17.2% | 6.8% |
| Renewal Term | 0.9143 | 0.8889 | 0.8205 | 0.8533 | 6.9% | 2.8% |
| Change Of Control | 0.7843 | 0.4516 | 0.3590 | 0.4000 | 15.3% | 0.0% |
| Non-Compete | 0.7568 | 0.7059 | 0.2857 | 0.4068 | 4.2% | 17.6% |
| Uncapped Liability | 0.7727 | 0.5000 | 0.4000 | 0.4444 | 11.0% | 10.7% |

## Jaccard Threshold Sensitivity

| Jaccard Threshold | Span Micro P | Span Micro R | Span Micro F1 | Span Macro F1 |
|---:|---:|---:|---:|---:|
| >= 0.3 | 0.8225 | 0.5142 | 0.6328 | 0.6111 |
| >= 0.5 | 0.8034 | 0.5022 | 0.6181 | 0.5948 |
| >= 0.7 | 0.7578 | 0.4738 | 0.5830 | 0.5580 |

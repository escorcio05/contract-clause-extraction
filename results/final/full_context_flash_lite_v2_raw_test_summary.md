# Evaluation Report — `full_context_flash_lite_v2_raw_test` (test split)

## Headline Metrics

| Metric | Value |
|---|---:|
| Contracts evaluated | 100 / 100 (skipped: 0) |
| **Span Micro F1** (Jaccard >= 0.5) | **0.6081** (P=0.7947, R=0.4925) |
| **Span Macro F1** (Jaccard >= 0.5) | **0.5867** (P=0.7471, R=0.5181) |
| **Presence Micro F1** | **0.8556** (P=0.8691, R=0.8425) |
| **Presence Macro F1** | **0.8231** (P=0.8391, R=0.8514) |
| Hallucination rate | 6.84% (31/453 quotes) |
| Absent-clause FP rate | 10.68% (58/543) |
| Schema failure rate | 0.00% (0/100) |
| Cost per contract | $0.00504 (total: $0.5041) |
| Latency p50 / p95 | 3845.6 ms / 46927.1 ms |

## Per-Category Breakdown

| Category | Presence F1 | Span P | Span R | Span F1 | Absent FPR | Hallucination |
|---|---:|---:|---:|---:|---:|---:|
| Governing Law | 1.0000 | 0.9875 | 0.9186 | 0.9518 | 0.0% | 5.0% |
| Expiration Date | 0.7971 | 0.9464 | 0.6023 | 0.7361 | 5.6% | 3.6% |
| Anti-Assignment | 0.9673 | 0.9125 | 0.6518 | 0.7604 | 16.0% | 6.2% |
| Cap On Liability | 0.6329 | 0.8400 | 0.1409 | 0.2414 | 0.0% | 16.0% |
| Termination For Convenience | 0.8000 | 0.6744 | 0.7436 | 0.7073 | 17.1% | 7.0% |
| Exclusivity | 0.8293 | 0.6042 | 0.3412 | 0.4361 | 18.8% | 6.2% |
| Renewal Term | 0.9067 | 0.8718 | 0.8095 | 0.8395 | 7.8% | 2.6% |
| Change Of Control | 0.7857 | 0.4118 | 0.3043 | 0.3500 | 15.4% | 2.9% |
| Non-Compete | 0.7368 | 0.7059 | 0.2791 | 0.4000 | 3.8% | 17.6% |
| Uncapped Liability | 0.7755 | 0.5161 | 0.3902 | 0.4444 | 11.4% | 16.1% |

## Jaccard Threshold Sensitivity

| Jaccard Threshold | Span Micro P | Span Micro R | Span Micro F1 | Span Macro F1 |
|---:|---:|---:|---:|---:|
| >= 0.3 | 0.8168 | 0.5062 | 0.6250 | 0.6051 |
| >= 0.5 | 0.7947 | 0.4925 | 0.6081 | 0.5867 |
| >= 0.7 | 0.7461 | 0.4624 | 0.5709 | 0.5477 |

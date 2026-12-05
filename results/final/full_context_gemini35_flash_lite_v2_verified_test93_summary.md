# Evaluation Report — `full_context_gemini35_flash_lite_v2_verified_test93` (test split)

## Headline Metrics

| Metric | Value |
|---|---:|
| Contracts evaluated | 93 / 93 (skipped: 0) |
| **Span Micro F1** (Jaccard >= 0.5) | **0.5961** (P=0.8025, R=0.4742) |
| **Span Macro F1** (Jaccard >= 0.5) | **0.5700** (P=0.7459, R=0.4950) |
| **Presence Micro F1** | **0.8273** (P=0.8696, R=0.7889) |
| **Presence Macro F1** | **0.7868** (P=0.8347, R=0.7888) |
| Hallucination rate | 0.00% (0/400 quotes) |
| Absent-clause FP rate | 10.22% (51/499) |
| Schema failure rate | 0.00% (0/93) |
| Cost per contract | $0.00514 (total: $0.4784) |
| Latency p50 / p95 | 3880.4 ms / 47929.0 ms |

## Per-Category Breakdown

| Category | Presence F1 | Span P | Span R | Span F1 | Absent FPR | Hallucination |
|---|---:|---:|---:|---:|---:|---:|
| Governing Law | 0.9796 | 0.9861 | 0.8765 | 0.9281 | 0.0% | 0.0% |
| Expiration Date | 0.7778 | 0.9400 | 0.5875 | 0.7231 | 5.9% | 0.0% |
| Anti-Assignment | 0.9437 | 0.9167 | 0.6111 | 0.7333 | 14.3% | 0.0% |
| Cap On Liability | 0.5634 | 0.8000 | 0.1203 | 0.2092 | 0.0% | 0.0% |
| Termination For Convenience | 0.7937 | 0.7027 | 0.7027 | 0.7027 | 15.4% | 0.0% |
| Exclusivity | 0.7945 | 0.6829 | 0.3457 | 0.4590 | 17.0% | 0.0% |
| Renewal Term | 0.9014 | 0.8889 | 0.8000 | 0.8421 | 6.9% | 0.0% |
| Change Of Control | 0.7692 | 0.4375 | 0.3590 | 0.3944 | 16.4% | 0.0% |
| Non-Compete | 0.6471 | 0.6429 | 0.2143 | 0.3214 | 4.1% | 0.0% |
| Uncapped Liability | 0.6977 | 0.4615 | 0.3333 | 0.3871 | 11.0% | 0.0% |

## Jaccard Threshold Sensitivity

| Jaccard Threshold | Span Micro P | Span Micro R | Span Micro F1 | Span Macro F1 |
|---:|---:|---:|---:|---:|
| >= 0.3 | 0.8200 | 0.4845 | 0.6091 | 0.5848 |
| >= 0.5 | 0.8025 | 0.4742 | 0.5961 | 0.5700 |
| >= 0.7 | 0.7650 | 0.4520 | 0.5682 | 0.5442 |

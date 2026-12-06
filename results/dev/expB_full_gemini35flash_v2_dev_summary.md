# Evaluation Report — `expB_full_gemini35flash_v2_dev` (dev split)

## Headline Metrics

| Metric | Value |
|---|---:|
| Contracts evaluated | 50 / 50 (skipped: 0) |
| **Span Micro F1** (Jaccard >= 0.5) | **0.6196** (P=0.7984, R=0.5063) |
| **Span Macro F1** (Jaccard >= 0.5) | **0.5914** (P=0.7522, R=0.5254) |
| **Presence Micro F1** | **0.8665** (P=0.8508, R=0.8828) |
| **Presence Macro F1** | **0.8300** (P=0.8198, R=0.8887) |
| Hallucination rate | 7.11% (18/253 quotes) |
| Absent-clause FP rate | 14.18% (37/261) |
| Schema failure rate | 0.00% (0/50) |
| Cost per contract | $0.01840 (total: $0.9198) |
| Latency p50 / p95 | 19025.2 ms / 189798.3 ms |

## Per-Category Breakdown

| Category | Presence F1 | Span P | Span R | Span F1 | Absent FPR | Hallucination |
|---|---:|---:|---:|---:|---:|---:|
| Governing Law | 0.9888 | 0.9778 | 0.9362 | 0.9565 | 16.7% | 6.7% |
| Expiration Date | 0.9367 | 0.9231 | 0.7347 | 0.8182 | 11.1% | 7.7% |
| Anti-Assignment | 0.9737 | 0.9231 | 0.5373 | 0.6792 | 15.4% | 10.3% |
| Cap On Liability | 0.5128 | 0.7273 | 0.1667 | 0.2712 | 4.5% | 9.1% |
| Termination For Convenience | 0.8947 | 0.9091 | 0.6452 | 0.7547 | 6.5% | 9.1% |
| Exclusivity | 0.7895 | 0.5909 | 0.2549 | 0.3562 | 20.6% | 4.5% |
| Renewal Term | 0.8148 | 0.6250 | 0.6250 | 0.6250 | 12.8% | 0.0% |
| Change Of Control | 0.7222 | 0.5217 | 0.3871 | 0.4444 | 25.0% | 4.3% |
| Non-Compete | 0.8667 | 0.8000 | 0.2791 | 0.4138 | 5.7% | 6.7% |
| Uncapped Liability | 0.8000 | 0.5238 | 0.6875 | 0.5946 | 19.4% | 9.5% |

## Jaccard Threshold Sensitivity

| Jaccard Threshold | Span Micro P | Span Micro R | Span Micro F1 | Span Macro F1 |
|---:|---:|---:|---:|---:|
| >= 0.3 | 0.8103 | 0.5138 | 0.6288 | 0.6039 |
| >= 0.5 | 0.7984 | 0.5063 | 0.6196 | 0.5914 |
| >= 0.7 | 0.7708 | 0.4887 | 0.5982 | 0.5681 |

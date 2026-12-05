# Evaluation Report — `expA_full_flash_lite_v1_dev` (dev split)

## Headline Metrics

| Metric | Value |
|---|---:|
| Contracts evaluated | 50 / 50 (skipped: 0) |
| **Span Micro F1** (Jaccard >= 0.5) | **0.5472** (P=0.7566, R=0.4286) |
| **Span Macro F1** (Jaccard >= 0.5) | **0.4998** (P=0.6991, R=0.4235) |
| **Presence Micro F1** | **0.8166** (P=0.8539, R=0.7824) |
| **Presence Macro F1** | **0.7516** (P=0.8291, R=0.7611) |
| Hallucination rate | 7.96% (18/226 quotes) |
| Absent-clause FP rate | 12.26% (32/261) |
| Schema failure rate | 0.00% (0/50) |
| Cost per contract | $0.00566 (total: $0.2832) |
| Latency p50 / p95 | 6381.1 ms / 42718.6 ms |

## Per-Category Breakdown

| Category | Presence F1 | Span P | Span R | Span F1 | Absent FPR | Hallucination |
|---|---:|---:|---:|---:|---:|---:|
| Governing Law | 1.0000 | 0.9773 | 0.9149 | 0.9451 | 0.0% | 6.8% |
| Expiration Date | 0.8000 | 0.8621 | 0.5102 | 0.6410 | 11.1% | 6.9% |
| Anti-Assignment | 0.9867 | 0.9211 | 0.5224 | 0.6667 | 7.7% | 10.5% |
| Cap On Liability | 0.5263 | 0.8182 | 0.1875 | 0.3051 | 0.0% | 9.1% |
| Termination For Convenience | 0.8000 | 0.6552 | 0.6129 | 0.6333 | 25.8% | 13.8% |
| Exclusivity | 0.7500 | 0.4800 | 0.2353 | 0.3158 | 26.5% | 4.0% |
| Renewal Term | 0.8148 | 0.5625 | 0.5625 | 0.5625 | 12.8% | 6.2% |
| Change Of Control | 0.8125 | 0.5556 | 0.3226 | 0.4082 | 13.9% | 5.6% |
| Non-Compete | 0.5714 | 0.7143 | 0.1163 | 0.2000 | 0.0% | 14.3% |
| Uncapped Liability | 0.4545 | 0.4444 | 0.2500 | 0.3200 | 8.3% | 0.0% |

## Jaccard Threshold Sensitivity

| Jaccard Threshold | Span Micro P | Span Micro R | Span Micro F1 | Span Macro F1 |
|---:|---:|---:|---:|---:|
| >= 0.3 | 0.7876 | 0.4461 | 0.5696 | 0.5234 |
| >= 0.5 | 0.7566 | 0.4286 | 0.5472 | 0.4998 |
| >= 0.7 | 0.6637 | 0.3759 | 0.4800 | 0.4399 |

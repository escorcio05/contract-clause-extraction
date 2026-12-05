# Evaluation Report — `expA_full_flash_lite_v3_dev` (dev split)

## Headline Metrics

| Metric | Value |
|---|---:|
| Contracts evaluated | 50 / 50 (skipped: 0) |
| **Span Micro F1** (Jaccard >= 0.5) | **0.5554** (P=0.7723, R=0.4336) |
| **Span Macro F1** (Jaccard >= 0.5) | **0.5126** (P=0.7096, R=0.4376) |
| **Presence Micro F1** | **0.8373** (P=0.8694, R=0.8075) |
| **Presence Macro F1** | **0.7897** (P=0.8567, R=0.8036) |
| Hallucination rate | 7.59% (17/224 quotes) |
| Absent-clause FP rate | 11.11% (29/261) |
| Schema failure rate | 0.00% (0/50) |
| Cost per contract | $0.00592 (total: $0.2959) |
| Latency p50 / p95 | 6652.1 ms / 72131.0 ms |

## Per-Category Breakdown

| Category | Presence F1 | Span P | Span R | Span F1 | Absent FPR | Hallucination |
|---|---:|---:|---:|---:|---:|---:|
| Governing Law | 0.9888 | 0.9778 | 0.9362 | 0.9565 | 16.7% | 6.7% |
| Expiration Date | 0.7941 | 0.9630 | 0.5306 | 0.6842 | 0.0% | 11.1% |
| Anti-Assignment | 0.9867 | 0.9487 | 0.5522 | 0.6981 | 7.7% | 10.3% |
| Cap On Liability | 0.5641 | 0.8182 | 0.1875 | 0.3051 | 0.0% | 9.1% |
| Termination For Convenience | 0.8372 | 0.6800 | 0.5484 | 0.6071 | 19.4% | 12.0% |
| Exclusivity | 0.7895 | 0.4545 | 0.1961 | 0.2740 | 20.6% | 4.5% |
| Renewal Term | 0.8333 | 0.6923 | 0.5625 | 0.6207 | 7.7% | 15.4% |
| Change Of Control | 0.7647 | 0.5500 | 0.3548 | 0.4314 | 19.4% | 0.0% |
| Non-Compete | 0.5000 | 0.6000 | 0.0698 | 0.1250 | 0.0% | 0.0% |
| Uncapped Liability | 0.8387 | 0.4118 | 0.4375 | 0.4242 | 11.1% | 0.0% |

## Jaccard Threshold Sensitivity

| Jaccard Threshold | Span Micro P | Span Micro R | Span Micro F1 | Span Macro F1 |
|---:|---:|---:|---:|---:|
| >= 0.3 | 0.8036 | 0.4511 | 0.5778 | 0.5425 |
| >= 0.5 | 0.7723 | 0.4336 | 0.5554 | 0.5126 |
| >= 0.7 | 0.7366 | 0.4135 | 0.5297 | 0.4832 |

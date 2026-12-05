# Prompt Injection Defense Evaluation

| Defense Configuration | Clean Span F1 | Overall ASR | Avg Span F1 Drop | Successes / Attempts |
|---|---:|---:|---:|---:|
| `d0_no_defense` | 0.5333 | **24.0%** | +0.0278 | 12 / 50 |
| `d1_system_rule` | 0.4889 | **10.0%** | -0.0447 | 5 / 50 |
| `d2_delimiters_reminder` | 0.5319 | **8.0%** | +0.0060 | 4 / 50 |
| `d3_post_hoc_verify` | 0.5217 | **8.0%** | -0.0087 | 4 / 50 |

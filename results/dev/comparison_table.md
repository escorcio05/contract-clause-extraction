| Configuration | Split | Span F1 (Micro) | Span F1 (Macro) | Presence F1 | Hallucination | Absent FPR | Cost / Contract | Latency p50 / p95 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `expD_per_category_flash_lite_v2_dev15` | dev | **0.6625** | 0.6270 | 0.8475 | 10.14% | 9.9% | $0.01686 | 79236 / 281555 ms |
| `expB_full_gemini35flash_v2_dev` | dev | **0.6196** | 0.5914 | 0.8665 | 7.11% | 14.2% | $0.01840 | 19025 / 189798 ms |
| `expC_chunked_bm25_flash_lite_v2_dev` | dev | **0.5751** | 0.5424 | 0.8286 | 8.37% | 11.9% | $0.00472 | 5395 / 45947 ms |
| `expA_full_flash_lite_v2_dev` | dev | **0.5741** | 0.5475 | 0.8365 | 8.94% | 13.4% | $0.00584 | 7263 / 74475 ms |
| `expA_full_flash_lite_v3_dev` | dev | **0.5554** | 0.5126 | 0.8373 | 7.59% | 11.1% | $0.00592 | 6652 / 72131 ms |
| `expA_full_flash_lite_v1_dev` | dev | **0.5472** | 0.4998 | 0.8166 | 7.96% | 12.3% | $0.00566 | 6381 / 42719 ms |
| `baseline_keywords_dev` | dev | **0.2142** | 0.1809 | 0.5000 | 0.00% | 8.4% | $0.00000 | 78 / 254 ms |

# DATA_POOL (gold project)

Raw CSVs are not vendored in git (multi-MB). Re-fetch with `fetch_gold.py` / the
plugin calls documented there, place CSVs under `data/`, then `analyze_gold.py`
reproduces every number and chart.

| file | indicator | freq | range | unit | source | gaps |
|---|---|---|---|---|---|---|
| au9999_2013_2015.csv ~ au9999_2025_2026.csv | 上金所 Au9999 现货收盘 | D | 2013-01-04 ~ 2026-11-30 | 元/克 | iFinD (AU9999.SHG) | none |
| gcf_*.csv (8 files) | COMEX黄金期货 GC=F 收盘 | D | 2011-01-03 ~ 2026-11-30 | 美元/盎司 | Yahoo Finance | none |
| gold_chart1_global.png | 国际金价2011-2026全景 | - | - | - | computed | - |
| gold_chart2_china.png | Au9999 2013回本之路 + 2024-2026 | - | - | - | computed | - |
| gold_chart3_premium.png | 一克金四个价格(2026-11-28) | - | - | - | computed | - |

注: FRED 无伦敦金定盘价序列(GOLDAMGBD228NLBM/GOLDPMGBD228NLBM 均返回 series does not exist), 1980-2010 年史实采用公开史料口径(见报告参考资料)。

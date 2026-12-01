# Gold Jewelry Premium Report (金价创新高，抢金首饰的人亏在哪 — 数据支撑)

A data-only, no-forecast research project: **when gold hits record highs, why do people rushing to buy gold jewelry still lose money?**

All conclusions are computed from market data; history, not prediction, answers every forward-looking question. Full write-up (Chinese): [数据支撑报告](./金价创新高_抢金首饰的人亏在哪_数据支撑报告.md).

## Key findings (computed from the data)

| # | Finding | Number |
|---|---|---|
| 1 | SGE Au9999 all-time high close | **1,243 CNY/g (2026-01-29)**, now 785 CNY/g → **-36.9% drawdown** |
| 2 | Instant round-trip loss on jewelry | Buy at brand tag price, sell same day at recycling price → **≈ -30%** (e.g. 2026-11-28: tag 1,093 vs recycle 767 CNY/g) |
| 3 | Tag price vs raw gold premium | **+347 CNY/g (+39%)** (Chow Tai Fook 2026-11-09), excluding craft fees |
| 4 | 2013 "Chinese Dama" episode | Buy-window avg 280 CNY/g → 2015 low 217 (-22.5%) → underwater **~6 years** (recovered Apr 2019) |
| 5 | 2011 peak episode | 1,889 USD/oz → 1,051 (-44.4%) → underwater **8.9 years** (recovered Jul 2020) |
| 6 | 1980 peak episode | 850 USD/oz → 252.9 (-70%) → **28 years** nominal / ~45 years inflation-adjusted |
| 7 | Bull market still favors raw gold | 2024-01 → 2026-01 peak: raw gold +157%; jewelry bought at +40% premium and sold at raw price: **only ~+84%** |

## Repository layout

```
├── 金价创新高_抢金首饰的人亏在哪_数据支撑报告.md   # full Chinese report with citations
├── fetch_gold.py        # data download (iFinD AU9999.SHG; documents Yahoo GC=F pulls)
├── analyze_gold.py      # all statistics + the 3 charts (prints every report number)
├── md2docx_gold.py      # md -> docx converter for the report
├── LICENSE              # MIT
├── .gitignore
└── data/
    ├── au9999_*.csv     # SGE Au9999 spot close, 2013-01-04 ~ 2026-11-30 (CNY/g)   [re-fetch]
    ├── gcf_*.csv        # COMEX gold futures GC=F close, 2011-01-03 ~ 2026-11-30    [re-fetch]
    ├── gold_chart*.png  # the 3 report figures                                   [generated]
    └── DATA_POOL.md     # data inventory
```

`[re-fetch]` = not vendored in git (multi-MB market data). `[generated]` = produced by `analyze_gold.py` (binary; regenerate locally, the report's image links resolve once they exist).

## Reproduce

```bash
python fetch_gold.py       # re-download Au9999 via iFinD plugin (paths inside are local; adjust DATA)
python analyze_gold.py     # prints every number, regenerates the 3 charts into data/
python md2docx_gold.py     # optional: report .docx
```

GC=F CSVs were pulled with the Yahoo Finance plugin (`get_historical_stock_prices`, 2-year chunks; see the chunk list at the bottom of `fetch_gold.py`). FRED was probed first — it does **not** carry the LBMA fixing series (`GOLDAMGBD228NLBM` / `GOLDPMGBD228NLBM` both return "series does not exist"); pre-2011 history uses documented public records.

## Data caveats

- Au9999 series starts 2013 — pre-2013 domestic numbers are cited from press/official sources, not recomputed.
- GC=F is the front-month futures close, not London spot; it can differ slightly from spot quotes used in press articles.
- The "300 tonnes / 100 billion CNY" 2013 buying-spree figure is widely quoted but has **no authoritative statistical support** (noted in the report; flagged by Caixin).
- Retail tag/recycle prices are snapshots from press reports on the stated dates, not continuous series.

## License

MIT — see [LICENSE](./LICENSE).

**Disclaimer**: research material for article writing, not investment advice. 仅供写作与研究参考，不构成投资建议。

# -*- coding: utf-8 -*-
"""拉取金价数据：FRED 伦敦金定盘价(1968至今) + iFinD 上金所Au9999."""
import json
import subprocess
import sys
import time

IGO = r"C:\Users\zhaoj\AppData\Roaming\kimi-desktop\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\igo_open_data\scripts\igo_open_data_tool.py"
IFIND = r"C:\Users\zhaoj\AppData\Roaming\kimi-desktop\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\ifind\scripts\ifind_tool.py"
DATA = r"C:\Users\zhaoj\Documents\Kimi\Workspaces\策略研究\data"


def run(cli, params, api_name=None, data_source=None):
    argv = [sys.executable, cli, "call"]
    if data_source:
        argv += ["--data-source", data_source]
    if api_name:
        argv += ["--api-name", api_name]
    argv += ["--params-json", json.dumps(params, ensure_ascii=True)]
    out = subprocess.run(argv, capture_output=True)
    text = out.stdout.decode("utf-8", errors="replace")
    err = out.stderr.decode("utf-8", errors="replace")
    return out.returncode, text, err


def fred(start, filepath):
    return run(IGO, {"id": "GOLDAMGBD228NLBM", "start": start, "limit": 10000,
                     "filepath": filepath}, api_name="fred_query", data_source="fred")


# ---- FRED chunks (daily, ~260/yr; 10000 cap -> ~38y per chunk) ----
# NOTE (verified 2026-12): FRED feed has NO LBMA fixing series;
# GOLDAMGBD228NLBM / GOLDPMGBD228NLBM both return "series does not exist".
fred_chunks = [
    ("1968-01-01", DATA + r"\gold_fred_1968_2000.csv"),
    ("2000-01-01", DATA + r"\gold_fred_2000_2026.csv"),
]

for start, fp in fred_chunks:
    for attempt in range(2):
        rc, text, err = fred(start, fp)
        head = (text or err)[:300]
        print(f"[FRED {start}] rc={rc} :: {head}")
        if rc == 0:
            break
        time.sleep(5)
    time.sleep(1)

# ---- iFinD AU9999.SHG, 3-year chunks from 2013 ----
ifind_chunks = [
    ("2013-01-01", "2015-12-31"),
    ("2016-01-01", "2018-12-31"),
    ("2019-01-01", "2021-12-31"),
    ("2022-01-01", "2024-12-31"),
    ("2025-01-01", "2026-12-31"),
]
for start, end in ifind_chunks:
    fp = DATA + rf"\au9999_{start[:4]}_{end[:4]}.csv"
    params = {
        "ticker": "AU9999.SHG",
        "start_date": start,
        "end_date": end,
        "interval": "D",
        "adjust": "none",
        "file_path": fp,
    }
    for attempt in range(2):
        rc, text, err = run(IFIND, params, api_name="ifind_get_price")
        head = (text or err)[:300]
        print(f"[iFinD {start}~{end}] rc={rc} :: {head}")
        if rc == 0:
            break
        time.sleep(5)
    time.sleep(1)

# ---- Yahoo Finance GC=F (COMEX gold futures), 2-year chunks ----
# Plugin: yahoo_finance/scripts/yahoo_finance_tool.py, api get_historical_stock_prices,
# params {"ticker":"GC=F","start_date":"...","end_date":"...","interval":"1d","file_path":"..."}
# Chunks used: 2011-2012, 2013-2014, 2015-2016, 2017-2018, 2019-2020, 2021-2022, 2023-2024, 2025-2026.

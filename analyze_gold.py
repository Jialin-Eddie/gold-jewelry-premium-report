# -*- coding: utf-8 -*-
"""金价创新高，抢金首饰的人亏在哪 —— 数据支撑分析
输出: 关键统计打印 + 3张图
"""
import glob
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

plt.rcParams["font.family"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False

DATA = "data"
GOLD = "#b8860b"
RED = "#c0392b"
BLUE = "#2c5f8a"
GRAY = "#666666"

# ---------------- load ----------------
au_files = sorted(glob.glob(f"{DATA}/au9999_2*.csv"))
au = pd.concat([pd.read_csv(f) for f in au_files], ignore_index=True)
au["time"] = pd.to_datetime(au["time"])
au = au.drop_duplicates("time").set_index("time").sort_index()["close"]
au.name = "Au9999(元/克)"

gcf_files = sorted(glob.glob(f"{DATA}/gcf_*.csv"))
gc = pd.concat([pd.read_csv(f) for f in gcf_files], ignore_index=True)
gc["Date"] = pd.to_datetime(gc["Date"]).dt.tz_localize(None).dt.normalize()
gc = gc.drop_duplicates("Date").set_index("Date").sort_index()["Close"]
gc.name = "COMEX金(美元/盎司)"

print("=" * 72)
print("数据范围: Au9999", au.index[0].date(), "->", au.index[-1].date(), f"({len(au)}行)")
print("数据范围: GC=F ", gc.index[0].date(), "->", gc.index[-1].date(), f"({len(gc)}行)")
print("缺失值:", au.isna().sum(), gc.isna().sum())

def drawdown_info(s, peak_date):
    """从peak_date的收盘到之后最低点, 以及创新低之后回到peak价位的时间"""
    after = s[s.index >= peak_date]
    px = s.loc[peak_date]
    if isinstance(px, pd.Series):  # 重复日期兜底
        px = px.iloc[0]
    trough = after.min()
    trough_d = after.idxmin()
    dd = trough / px - 1
    post = after[after.index > trough_d]
    rec = post[post >= px]
    rec_d = rec.index[0] if len(rec) else None
    yrs = (rec_d - peak_date).days / 365.25 if rec_d is not None else np.nan
    return px, trough, trough_d, dd, rec_d, yrs

# ---------------- (1) 2011 国际见顶 ----------------
print("\n" + "=" * 72)
print("(1) 2011年9月国际金价见顶 (GC=F)")
peak11 = gc.loc["2011-08-01":"2011-10-31"].idxmax()
px, trough, trough_d, dd, rec_d, yrs = drawdown_info(gc, peak11)
print(f"峰值收盘: {px:.1f} 美元/盎司 ({peak11.date()})")
print(f"最低收盘: {trough:.1f} ({trough_d.date()})  最大跌幅 {dd:.1%}")
print(f"收复前高: {rec_d.date() if rec_d is not None else '未收复'}  历时 {yrs:.1f} 年")

# ---------------- (2) 2013 中国大妈 episode ----------------
print("\n" + "=" * 72)
print("(2) 2013年4-6月 抢购窗口 (GC=F 与 Au9999)")
crashes = gc.loc["2013-04-11":"2013-04-17"].pct_change() * 100
print("2013-04-12 ~ 04-16 每日涨跌(%):")
print(crashes.round(2).to_string())

buy_win = gc.loc["2013-04-16":"2013-06-30"]
buy_avg = buy_win.mean()
print(f"\n抢购窗口(4/16-6/30)平均收盘: {buy_avg:.0f} 美元/盎司")
px13 = buy_avg
after = gc[gc.index >= buy_win.index[-1]]
trough15 = after.loc["2013-07-01":"2016-06-30"].min()
trough15_d = after.loc["2013-07-01":"2016-06-30"].idxmin()
print(f"此后最低: {trough15:.0f} ({trough15_d.date()})  相对窗口均价 {trough15/px13-1:.1%}")
post = after[after.index > trough15_d]
rec = post[post >= px13]
rec_d = rec.index[0]
print(f"见底后窗口均价回本日: {rec_d.date()}  距2013年抢购 {(rec_d - buy_win.index[-1]).days/365.25:.1f} 年")

print("\n-- Au9999 国内口径 --")
buy_cn = au.loc["2013-04-16":"2013-06-30"]
print(f"抢购窗口均价: {buy_cn.mean():.0f} 元/克  区间 {buy_cn.min():.0f}~{buy_cn.max():.0f}")
low_cn = au.loc["2013-07-01":"2016-06-30"].min()
low_cn_d = au.loc["2013-07-01":"2016-06-30"].idxmin()
print(f"此后最低: {low_cn:.1f} 元/克 ({low_cn_d.date()})  相对窗口均价 {low_cn/buy_cn.mean()-1:.1%}")
rec_cn = au[(au.index > low_cn_d) & (au >= buy_cn.mean())]
print(f"见底后首次回本日: {rec_cn.index[0].date()}  距2013年抢购 {(rec_cn.index[0] - buy_cn.index[-1]).days/365.25:.1f} 年")
below = au[(au.index > low_cn_d) & (au < buy_cn.mean())]
perm_rec = au[au.index > below.index[-1]].index[0]
print(f"最后一次低于窗口均价: {below.index[-1].date()}  站稳回本: {perm_rec.date()}  距2013年抢购 {(perm_rec - buy_cn.index[-1]).days/365.25:.1f} 年")
# 2015-12 低点精确值
print(f"Au9999 2015-12最低收盘: {au.loc['2015-12-01':'2015-12-31'].min():.1f}")

# ---------------- (3) 2024-2026 本轮 ----------------
print("\n" + "=" * 72)
print("(3) 2024-2026 本轮行情")
def yr_end(s, y):
    return s[s.index <= f"{y}-12-31"].iloc[-1]
def yr_start(s, y):
    return s[s.index >= f"{y}-01-01"].iloc[0]
r24 = yr_end(gc, 2024) / yr_start(gc, 2024) - 1
r25 = yr_end(gc, 2025) / yr_end(gc, 2024) - 1
print(f"GC=F 2024年涨幅 {r24:.1%}; 2025年涨幅 {r25:.1%}")
peak26 = gc.loc["2026-01-01":].idxmax()
px26 = gc.loc[peak26]
last26 = gc.iloc[-1]
print(f"2026年最高收盘: {px26:.0f} ({peak26.date()})  最新 {last26:.0f} ({gc.index[-1].date()})  回撤 {last26/px26-1:.1%}")
# 2025 创新高次数(收盘创历史新高)
hist = gc.cummax()
n_ath_25 = ((gc == hist) & (gc.index >= "2025-01-01") & (gc.index < "2026-01-01")).sum()
n_ath_all = (gc == hist).sum()
print(f"GC=F 2011年以来收盘创新高天数: 合计{n_ath_all}, 其中2025年{n_ath_25}")

print("\n-- Au9999 国内口径 --")
r24c = yr_end(au, 2024) / yr_start(au, 2024) - 1
r25c = yr_end(au, 2025) / yr_end(au, 2024) - 1
print(f"Au9999 2024年涨幅 {r24c:.1%}; 2025年涨幅 {r25c:.1%}")
peak26c = au.loc["2026-01-01":].idxmax()
px26c = au.loc[peak26c]
last26c = au.iloc[-1]
print(f"2026年最高收盘: {px26c:.0f} 元/克 ({peak26c.date()})  最新 {last26c:.0f} ({au.index[-1].date()})  回撤 {last26c/px26c-1:.1%}")
jan26 = yr_start(au, 2026)
apr_low = au.loc["2026-04-01":"2026-04-30"].min()
apr_d = au.loc["2026-04-01":"2026-04-30"].idxmin()
print(f"2026年初 {jan26:.0f} 元/克; 4月最低 {apr_low:.0f} ({apr_d.date()})  年内最大跌幅 {apr_low/au.loc['2026-01-01':'2026-03-31'].max()-1:.1%}")
ytd26 = last26c / yr_end(au, 2025) - 1
print(f"2026年初至今 Au9999: {ytd26:.1%}")

# ---------------- (4) 金饰买卖价差测算 ----------------
print("\n" + "=" * 72)
print("(4) 金饰一买一卖价差测算 (公开报价, 2026-11-28 前后)")
snap = {"上金所原料(Au9999)": (782, "2026-11-28 现货"),
        "水贝批发(足金999)": (933, "工费另计10-35元/克"),
        "周大福挂牌": (1093, "未含工费"),
        "足金999回收": (767, "熔回金料价")}
for k, (v, note) in snap.items():
    print(f"  {k}: {v} 元/克 ({note})")
buy = 1093 * 50
sell = 767 * 50
print(f"  例: 50克手镯 买入 {buy:,.0f} 元, 即刻回收 {sell:,.0f} 元, 价差 {- (sell-buy):,.0f} 元 ({sell/buy-1:.1%})")
print(f"  不含工费; 若按常见古法工费30-80元/克, 实际到手亏损更大")

# 8月高点例 (腾讯 2026-08-07): 挂牌1297, 回收910
b2, s2 = 1297 * 50, 910 * 50
print(f"  例(2026-08-07): 50克 挂牌1297买入 {b2:,.0f}, 当日回收 {s2:,.0f}, 即刻价差 {s2/b2-1:.1%}")

# 金价大涨中金饰持有者仍少赚
print("\n  2024-01-02 -> 2026高点 Au9999 原料涨幅:", f"{au.loc[peak26c]/au.loc['2024-01-02']-1:.0%}")
prem = 1.40  # 2024年高点时期品牌挂牌溢价约30-40%
print(f"  若以+{prem-1:.0%}溢价买金饰、按原料价回收, 同期回收口径涨幅仅约 {(au.loc[peak26c]/au.loc['2024-01-02'])/prem-1:.0%}")

# ---------------- charts ----------------
print("\n生成图表 ...")

# ---- 图1: GC=F 2011-2026 全景 ----
fig, ax = plt.subplots(figsize=(11, 5.2), dpi=130)
ax.plot(gc.index, gc.values, color=GOLD, lw=1.2)
ax.set_title("图1  国际金价(COMEX黄金期货, 美元/盎司): 2011年见顶后的两轮'高位接盘' ", fontsize=12)
ann = [
    ("2011-08-22", "2011年高点 1889(收盘)\n→2015年低点1051 (-44%)\n→2020年7月才回本 (8.9年)", (-320, -60)),
    ("2013-04-16", "2013-04 暴跌1550→1321\n'中国大妈'进场", (-30, -120)),
    ("2015-12-17", "2015-12低点 1051", (10, -60)),
    ("2020-07-23", "2020-07 收复2011年高点", (-260, 30)),
    ("2025-10-17", "2025年 4379\n(全年30+次创新高)", (10, 30)),
    (peak26, f"2026年 {px26:.0f}\n现回撤至 {last26:.0f}", (-160, 60)),
]
for d, txt, off in ann:
    d = pd.Timestamp(d)
    v = gc.asof(d)
    ax.annotate(txt, xy=(d, v), xytext=off, textcoords="offset points", fontsize=8.5,
                arrowprops=dict(arrowstyle="->", color=GRAY, lw=0.8), color="#333333")
ax.set_ylabel("美元/盎司")
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(f"{DATA}/gold_chart1_global.png")
plt.close(fig)

# ---- 图2: Au9999 2013-2026 国内 + 2026 放大 ----
fig, axes = plt.subplots(2, 1, figsize=(11, 8), dpi=130, sharex=False,
                         gridspec_kw={"height_ratios": [1, 1]})
ax = axes[0]
ax.plot(au.index, au.values, color=GOLD, lw=1.1)
ax.axhspan(buy_cn.mean() * 0.97, buy_cn.mean() * 1.03, color=RED, alpha=0.12)
ax.axhline(buy_cn.mean(), color=RED, ls="--", lw=0.9)
ax.annotate(f"2013年4-6月抢购窗口均价 {buy_cn.mean():.0f} 元/克\n2015年最低 {low_cn:.0f} 元/克 ({low_cn/buy_cn.mean()-1:.0%})\n{perm_rec.date()} 才站稳回本 —— 套了约{(perm_rec-buy_cn.index[-1]).days/365.25:.0f}年\n(2016年6月曾因脱欧冲高短暂回本)",
            xy=(pd.Timestamp("2014-01-02"), buy_cn.mean()), xytext=(30, -8),
            textcoords="offset points", fontsize=9, color=RED)
ax.set_title("图2  上金所Au9999(元/克): 2013年'抢金'的回本之路", fontsize=12)
ax.set_ylabel("元/克"); ax.grid(alpha=0.25)

ax = axes[1]
w = au.loc["2024-01-01":]
ax.plot(w.index, w.values, color=GOLD, lw=1.3)
ax.annotate(f"2026年高点 {px26c:.0f} ({peak26c.date()})\n最新 {last26c:.0f} ({au.index[-1].date()})  高点回撤 {last26c/px26c-1:.0%}\n2024年以来原料金涨幅 {au.loc[peak26c]/yr_start(au, 2024)-1:.0%}",
            xy=(peak26c, px26c), xytext=(-300, -70), textcoords="offset points",
            fontsize=9, arrowprops=dict(arrowstyle="->", color=GRAY, lw=0.8), color="#333333")
ax.set_title("图3  2024年以来的快速上涨与2026年的大幅回调", fontsize=12)
ax.set_ylabel("元/克"); ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(f"{DATA}/gold_chart2_china.png")
plt.close(fig)

# ---- 图4: 2026-11-28 一克金子的四个价格 ----
fig, ax = plt.subplots(figsize=(9, 5), dpi=130)
labels = ["原料价\nAu9999", "水贝批发\n(工费另计)", "品牌挂牌\n周大福", "回收价\n熔回金料"]
vals = [782, 933, 1093, 767]
colors = [GRAY, BLUE, GOLD, RED]
bars = ax.bar(labels, vals, color=colors, width=0.55)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 12, f"{v} 元/克", ha="center", fontsize=11, fontweight="bold")
ax.annotate("", xy=(2.35, 1093), xytext=(2.35, 782),
            arrowprops=dict(arrowstyle="<->", color="black"))
ax.text(2.42, 935, "买入即锁定\n约 -311元/克\n(-28%) 的价差", fontsize=9, va="center")
ax.set_ylim(600, 1200)
ax.set_title("图4  同一天(2026-11-28前后), 一克足金的四个价格\n买金饰的钱 ≠ 黄金本身的钱: 工费、品牌溢价、税费在回收端全部归零", fontsize=11.5)
ax.grid(axis="y", alpha=0.25)
fig.tight_layout()
fig.savefig(f"{DATA}/gold_chart3_premium.png")
plt.close(fig)

print("图表已保存: gold_chart1_global.png / gold_chart2_china.png / gold_chart3_premium.png")

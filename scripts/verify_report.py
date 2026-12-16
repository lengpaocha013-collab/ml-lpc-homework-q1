# -*- coding: utf-8 -*-
"""逐项核对 HTML 分析报告与 Notebook / 结果数据的一致性。

运行（从仓库根目录）：
    C:\\Users\\Lenovo\\anaconda3\\python.exe scripts\\verify_report.py

核对内容：
1. 从 outputs/2026-12-16-enterprise_metrics.parquet 与 outputs/2026-12-16-yearly_coverage.csv
   重新计算关键统计量，与 Notebook 第 7 小题生成的 report_data.json 比对；
2. 核对 report_data.json 与已执行 Notebook 中第 7 小题的实际输出文字一致；
3. 逐项检查 HTML 报告中的数值（含格式化）、单位、两张简表、结论边界声明与本地图片引用。
任一项失败则退出码为 1。
"""
import json
import re
import sys
from pathlib import Path

import polars as pl

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
JSON_PATH = OUT / "2026-12-16-report_data.json"
HTML_PATH = OUT / "2026-12-16-analysis_report.html"
NB_PATH = ROOT / "第一题-企业经营分析.ipynb"
METRICS_PATH = OUT / "2026-12-16-enterprise_metrics.parquet"
COVERAGE_PATH = OUT / "2026-12-16-yearly_coverage.csv"

failures = []


def check(name, cond, detail=""):
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f" —— {detail}" if detail else ""))
    if not cond:
        failures.append(name)


def money(x, dp=2):
    return f"{x:,.{dp}f}"


def pct(x, dp=2):
    return f"{x * 100:.{dp}f}%"


def num(x, dp=4):
    return f"{x:.{dp}f}"


def close(a, b, tol=1e-6):
    return abs(a - b) <= tol


data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
html = HTML_PATH.read_text(encoding="utf-8")
metrics = pl.read_parquet(METRICS_PATH)
coverage = pl.read_csv(COVERAGE_PATH)

q1, q2, q3, q4 = data["q1"], data["q2"], data["q3"], data["q4"]

print("=" * 70)
print("一、从结果表独立重算，与 report_data.json 比对")
print("=" * 70)

# 基础规模
check("企业年度表 5025 行", metrics.height == 5025 == q4["total_records"], f"{metrics.height}")
check("企业总数 1000 家", metrics["firm_id"].n_unique() == 1000 == q4["total_firms"])

# ① 分布统计
rev, pm = metrics["revenue"].drop_nulls(), metrics["profit_margin"].drop_nulls()
for key, s in (("revenue", rev), ("margin", pm)):
    exp = {
        "n": len(s), "mean": s.mean(), "median": s.median(), "std": s.std(ddof=1),
        "q1": s.quantile(0.25, interpolation="linear"), "q3": s.quantile(0.75, interpolation="linear"),
        "min": s.min(), "max": s.max(),
    }
    ok = all(close(exp[k], q1[key][k]) for k in exp)
    check(f"① {key} 分布统计（n/均值/中位数/标准差/Q1/Q3/最小/最大）与 JSON 一致", ok,
          f"n={exp['n']} mean={exp['mean']:.4f} median={exp['median']:.4f} std={exp['std']:.4f}")

check("① 营收为 0 的条数 46",
      int((metrics["revenue"] == 0).sum()) == q1["revenue_zero_count"] == 46)
check("① 营收正数条数 4812",
      int((metrics["revenue"] > 0).sum()) == q1["revenue_positive_count"] == 4812)
check("① 利润率为负 1429 条 / 30.4%",
      int((metrics["profit_margin"] < 0).sum()) == q1["margin_negative_count"] == 1429
      and close(q1["margin_negative_share"], 1429 / 4707, 1e-9))
check("① 利润率有效 4707 条", int(metrics["profit_margin"].is_not_null().sum()) == q1["margin_valid"] == 4707)

# ② 2019 服务业
g = metrics.filter((pl.col("report_year") == 2019) & (pl.col("industry") == "服务业")
                   & pl.col("profit_margin").is_not_null())
P, R = g["net_profit"].sum(), g["revenue"].sum()
arith, agg = g["profit_margin"].mean(), P / R
check("② 2019 服务业 企业数 175", g.height == q2["n"] == 175)
check("② 算术平均 0.0978 与 2019 服务业重算一致", close(arith, q2["arithmetic_mean"]), f"{arith:.6f}")
check("② 汇总比率 0.0684 与 Σ净利润/Σ营收重算一致", close(agg, q2["aggregate_ratio"]), f"{agg:.6f}")
check("② 营收合计 1,233,884.63、净利润合计 84,389.43 万元",
      close(P, 84389.43, 0.01) and close(R, 1233884.63, 0.01)
      and close(q2["net_profit_sum"], 84389.43, 0.01) and close(q2["revenue_sum"], 1233884.63, 0.01))
for firm in q2["firms"]:
    r = g.filter(pl.col("firm_id") == firm["firm_id"])
    loo = (P - r["net_profit"][0]) / (R - r["revenue"][0])
    ok = (r.height == 1 and close(r["revenue"][0], firm["revenue"], 0.01)
          and close(r["net_profit"][0], firm["net_profit"], 0.01)
          and close(r["profit_margin"][0], firm["profit_margin"])
          and close(loo, firm["loo_aggregate"])
          and close(loo - agg, firm["loo_delta"])
          and close(firm["revenue_share"], r["revenue"][0] / R))
    check(f"② 留一法 {firm['firm_id']} 营收/净利润/利润率/占比/删去后比率与重算一致", ok,
          f"LOO={loo:.4f} ({loo - agg:+.4f})")

# ③ 2020→2021 样本范围
rv = metrics.filter(pl.col("revenue").is_not_null())
r20 = rv.filter(pl.col("report_year") == 2020)
r21 = rv.filter(pl.col("report_year") == 2021)
both = r20.select(["firm_id", "revenue"]).join(r21.select(["firm_id", "revenue"]), on="firm_id", how="inner")
only20 = r20.select(["firm_id"]).join(r21.select(["firm_id"]), on="firm_id", how="anti")
only21 = r21.select(["firm_id"]).join(r20.select(["firm_id"]), on="firm_id", how="anti")
check("③ 全样本 756→792 家、平衡样本 687 家、仅 2020 年 69 家、仅 2021 年 105 家",
      (r20.height, r21.height, both.height, only20.height, only21.height) == (756, 792, 687, 69, 105)
      and (q3["full"]["n_2020"], q3["full"]["n_2021"], q3["balanced"]["n"]) == (756, 792, 687)
      and (q3["only_2020"]["n"], q3["only_2021"]["n"]) == (69, 105))
check("③ 全样本均值/差额与重算一致（6345.81→6330.95，-14.86）",
      close(r20["revenue"].mean(), q3["full"]["mean_2020"], 1e-6)
      and close(r21["revenue"].mean(), q3["full"]["mean_2021"], 1e-6)
      and close(r21["revenue"].mean() - r20["revenue"].mean(), q3["full"]["diff"], 1e-6))
jbal = (r20.select(["firm_id", "revenue"]).rename({"revenue": "r20"})
        .join(r21.select(["firm_id", "revenue"]).rename({"revenue": "r21"}), on="firm_id", how="inner"))
check("③ 平衡样本 2020/2021 均值与差额与重算一致（6353.99→6577.86，+223.88）",
      jbal.height == 687
      and close(jbal["r20"].mean(), q3["balanced"]["mean_2020"], 1e-6)
      and close(jbal["r21"].mean(), q3["balanced"]["mean_2021"], 1e-6)
      and close(jbal["r21"].mean() - jbal["r20"].mean(), q3["balanced"]["diff"], 1e-6),
      f"{jbal['r20'].mean():.2f} -> {jbal['r21'].mean():.2f} ({jbal['r21'].mean() - jbal['r20'].mean():+.2f})")
check("③ 仅 2021 年有值均值 4715.40、仅 2020 年有值均值 6264.40",
      close(r21.filter(pl.col("firm_id").is_in(only21["firm_id"]))["revenue"].mean(), q3["only_2021"]["mean_2021"], 1e-6)
      and close(r20.filter(pl.col("firm_id").is_in(only20["firm_id"]))["revenue"].mean(), q3["only_2020"]["mean_2020"], 1e-6))
check("③ 两种口径差额之差 238.74 万元",
      close(q3["diff_gap"], 238.740516, 1e-4), f"{q3['diff_gap']:.4f}")

# ④ 缺失与未匹配
for key, exp_count in (("revenue", 167), ("net_profit", 116), ("assets", 14), ("liabilities", 8),
                       ("equity", 8), ("employees", 8), ("industry", 182), ("exit_date", 4900)):
    check(f"④ {key} 缺失 {exp_count} 条（{exp_count / 5025 * 100:.2f}%）",
          metrics[key].null_count() == exp_count == q4["missing"][key]["count"]
          and close(q4["missing"][key]["share"], exp_count / 5025, 1e-9))
check("④ 未匹配登记 11 条 / 2 家（E000081、E000559）",
      q4["unmatched_registry"] == {"rows": 11, "firms": 2, "firm_ids": ["E000081", "E000559"]}
      and metrics.filter(pl.col("firm_name").is_null()).height == 11)
check("④ 年度覆盖表合计：未匹配登记 11、未匹配属性 58、已匹配但行业为空 124、行业缺失 182",
      coverage["未匹配登记记录数"].sum() == 11
      and coverage["未匹配属性记录数"].sum() == 58
      and coverage["已匹配但行业为空"].sum() == 124
      and coverage["行业缺失合计"].sum() == 182
      and q4["unmatched_attr"]["rows"] == 58 and q4["unmatched_attr"]["firms"] == 51
      and q4["matched_industry_blank"] == 124
      and q4["unmatched_attr"]["rows"] + q4["matched_industry_blank"] == 182)
check("④ 利润率有效且行业已知 4542 条（90.39%）",
      metrics.filter(pl.col("profit_margin").is_not_null() & pl.col("industry").is_not_null()).height
      == q4["industry_known_margin_valid"] == 4542)

print("=" * 70)
print("二、核对 JSON 与已执行 Notebook 第 7 小题实际输出")
print("=" * 70)
nb = json.loads(NB_PATH.read_text(encoding="utf-8"))
code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
last_outputs = "\n".join(
    "".join(o.get("text", [])) for o in code_cells[-1].get("outputs", []) if o.get("output_type") == "stream"
)
check("Notebook 最后一个代码单元为第 7 小题整理代码", "报告与核对使用" in "".join(code_cells[-1]["source"]))
nb_expect = ["n': 4858", "mean': 6662.03", "median': 3589.03", "std': 19063.66",
             "算术平均 0.0978，汇总比率 0.0684", "差额 -14.86 万元",
             "687 家 6353.99 → 6577.86", "差额 +223.88 万元",
             "缺失 167 条，占 3.32%", "缺失 182 条，占 3.62%", "缺失 4900 条，占 97.51%",
             "未匹配属性 58 条（51 家）"]
missing_nb = [s for s in nb_expect if s not in last_outputs]
check("Notebook 实际输出包含引用的关键数值", not missing_nb, str(missing_nb))
check("Notebook 全程无 error 输出",
      all(o.get("output_type") != "error" for c in code_cells for o in c.get("outputs", [])))

print("=" * 70)
print("三、逐项核对 HTML 报告（数值、单位、简表、结论、图片）")
print("=" * 70)
check("HTML 结构完整（DOCTYPE/html/head/body 闭合）",
      html.startswith("<!DOCTYPE html>") and html.rstrip().endswith("</html>") and "<meta charset=\"utf-8\">" in html)
check("HTML 不依赖外部网络资源（无 http/https 外链）", "http://" not in html and "https://" not in html)
check("HTML 文件可正常按 UTF-8 读取且内容完整（字符数）", len(html) > 10000, f"{len(html)} 字符")

# 数值（格式化后在 HTML 中出现）
must_numbers = [
    money(q1["revenue"]["mean"]), money(q1["revenue"]["median"]), money(q1["revenue"]["std"]),
    money(q1["revenue"]["q1"]), money(q1["revenue"]["q3"]), money(q1["revenue"]["max"]),
    num(q1["margin"]["mean"]), num(q1["margin"]["median"]), num(q1["margin"]["std"]),
    num(q1["margin"]["q1"]), num(q1["margin"]["q3"]), num(q1["margin"]["min"]),
    pct(q1["margin_negative_share"], 1), f"{q1['margin_negative_count']:,}",
    num(q2["arithmetic_mean"]), pct(q2["arithmetic_mean"]), num(q2["aggregate_ratio"]), pct(q2["aggregate_ratio"]),
    f"{q2['difference'] * 100:+.2f}".lstrip("+"),
    money(q2["revenue_sum"]), money(q2["net_profit_sum"]),
    pct(q2["firms"][0]["revenue_share"]), pct(q2["firms"][0]["net_profit_share"]),
    num(q2["firms"][0]["loo_aggregate"]), pct(q2["firms"][0]["loo_aggregate"]),
    f"{q2['firms'][1]['loo_delta'] * 100:+.2f}", f"{q2['firms'][2]['loo_delta'] * 100:+.2f}",
    money(q3["full"]["mean_2020"]), money(q3["full"]["mean_2021"]),
    f"{q3['full']['diff']:+.2f}", f"{q3['balanced']['diff']:+.2f}",
    money(q3["balanced"]["mean_2020"]), money(q3["balanced"]["mean_2021"]),
    money(q3["only_2021"]["mean_2021"]), money(q3["only_2020"]["mean_2020"]),
    f"{q3['diff_gap']:,.2f}", f"{q4['total_records']:,}", f"{q4['total_firms']:,}",
    f"{q4['missing']['revenue']['count']:,}", pct(q4["missing"]["revenue"]["share"]),
    f"{q4['missing']['net_profit']['count']:,}", pct(q4["missing"]["net_profit"]["share"]),
    f"{q4['missing']['industry']['count']:,}", pct(q4["missing"]["industry"]["share"]),
    f"{q4['missing']['exit_date']['count']:,}", pct(q4["missing"]["exit_date"]["share"]),
    f"{q4['margin_valid']:,}", pct(q4["margin_valid_share"]),
    f"{q4['industry_known_margin_valid']:,}", pct(q4["industry_known_margin_valid"] / q4["total_records"]),
]
# 负差额 "-14.86" 在 HTML 中以 "-14.86" 出现；"-2.94" 个百分点同
missing_nums = [s for s in must_numbers if s not in html]
check(f"HTML 包含全部 {len(must_numbers)} 个由 JSON 格式化的关键数值", not missing_nums, str(missing_nums))
for token in ["E000002", "E000946", "E000686", "REP-E000002-2019-1", "2019 年 服务业",
              "2020→2021", "E000081", "E000559", "简表 1", "简表 2"]:
    check(f"HTML 包含关键标识：{token}", token in html)

# 单位
for unit in ["万元", "万元/人", "个百分点", "小数", "样本标准差"]:
    check(f"HTML 标明单位/口径：{unit}", unit in html)
check("HTML 说明 0.0825 即 8.25% 的小数口径", "0.0825 即 8.25%" in html)
check("HTML 简表 1 含企业数 175 家与两种利润率行",
      "2019 年 服务业：两种利润率算法对比（企业数 175 家）" in html
      and "算术平均利润率（各企业利润率的简单平均）" in html
      and "汇总比率利润率（组内净利润合计 ÷ 营业收入合计）" in html)
check("HTML 简表 2 含全样本 756 → 792、平衡样本 687 两种口径行",
      "全样本（各年营业收入非缺失的全部企业）</td><td>756 → 792</td>" in html
      and "平衡样本（两年营业收入均有值的共同企业）</td><td>687</td>" in html)

# 结论边界
conclusion_phrases = [
    "右偏、长尾分布",
    "集中在约 8% 附近、正负两端分散",
    "差异主要来自一家企业",
    "大营收企业（不论利润率高低）对汇总比率影响大，小企业影响微弱",
    "两种口径结论方向相反",
    "样本范围（企业进出）会改变甚至反转结论",
    "不能把有效样本结果外推为全体企业的真实水平",
    "不能做行业全覆盖的结构判断",
    "不能判断企业退出、存活与存续期",
    "不能作因果结论或长期外推",
    "组间统计差异与样本均值变化本身不能证明因果关系",
    "不能据极端记录推断总体比例",
]
missing_concl = [s for s in conclusion_phrases if s not in html]
check("HTML 的四问结论与边界声明齐全", not missing_concl, str(missing_concl))
check("HTML 未作因果性断言（存在否定式声明，无肯定式因果断言）",
      "不能证明因果关系" in html and "证明了因果" not in html
      and "导致利润率低" not in html and "规模导致" not in html)

# 图片引用
imgs = re.findall(r'<img[^>]+src="([^"]+)"', html)
check("HTML 引用 3 张本地图片", len(imgs) == 3, str(imgs))
for src in imgs:
    check(f"图片存在：{src}", (OUT / src).is_file() and not src.startswith("http"))
for fig_alt in ["营业收入直方图与箱形图", "利润率直方图与箱形图", "相邻年份平均营业收入差额折线图"]:
    check(f"HTML 图片说明含：{fig_alt}", fig_alt in html)

# 口径：指标定义表与实际有效数
check("HTML 指标定义表含 4 项指标及有效记录数（4707/4960/4799/3572）",
      all(s in html for s in ["利润率", "资产负债率", "人均营业收入", "营业收入同比增长率",
                              ">4,707<", ">4,960<", ">4,799<", ">3,572<"]))
check("HTML 记录 24 组中 15 组低于、9 组高于",
      f"{q2['groups_total']} 组" in html and f"{q2['groups_lower']} 组汇总比率利润率低于算术平均、{q2['groups_higher']} 组高于" in html)

print("=" * 70)
if failures:
    print(f"核对结果：FAIL（{len(failures)} 项未通过）")
    for f in failures:
        print("  -", f)
    sys.exit(1)
print("核对结果：ALL PASS —— HTML 与 Notebook/结果数据的数值、单位、简表与结论一致")

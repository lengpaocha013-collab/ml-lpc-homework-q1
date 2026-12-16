# -*- coding: utf-8 -*-
"""依据 Notebook 第 7 小题生成的 report_data.json 制作独立 HTML 分析报告。

运行（从仓库根目录）：
    C:\\Users\\Lenovo\\anaconda3\\python.exe scripts\\build_report.py

输入：outputs/2026-12-16-report_data.json（必须由已执行的 Notebook 写出）
输出：outputs/2026-12-16-analysis_report.html
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "outputs" / "2026-12-16-report_data.json"
OUT_PATH = ROOT / "outputs" / "2026-12-16-analysis_report.html"

data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
q1, q2, q3, q4 = data["q1"], data["q2"], data["q3"], data["q4"]
rev, pm = q1["revenue"], q1["margin"]


def money(x, dp=2):
    return f"{x:,.{dp}f}"


def signed(x, dp=2):
    return f"{x:+,.{dp}f}"


def pct(x, dp=2):
    return f"{x * 100:.{dp}f}%"


def pp(x):
    """小数差 → 百分点字符串（如 -0.0294 → '-2.94'）"""
    return f"{x * 100:+.2f}"


def num(x, dp=4):
    return f"{x:.{dp}f}"


def signed4(x, dp=4):
    return f"{x:+.{dp}f}"


f_main, f946, f686 = q2["firms"]
m = q4["missing"]
c_miss = {k: v["count"] for k, v in m.items()}
s_miss = {k: v["share"] for k, v in m.items()}

# 五对相邻年份（来自 Notebook 第 6 小题表）
pairs = q3["all_pairs"]
pair_rows = "\n".join(
    f"<tr><td>{p['相邻年份']}</td><td>{p['全样本_上年企业数']} → {p['全样本_本年企业数']}</td>"
    f"<td class=\"num\">{signed(p['全样本_差额（万元）'])}</td><td>{p['平衡样本_企业数']}</td>"
    f"<td class=\"num\">{signed(p['平衡样本_差额（万元）'])}</td></tr>"
    for p in pairs
)
bal_vals = [p["平衡样本_差额（万元）"] for p in pairs]
full_vals = [p["全样本_差额（万元）"] for p in pairs]
bal_min, bal_max = min(bal_vals), max(bal_vals)
full_pos = [v for v in full_vals if v > 0]
full_pos_min, full_pos_max = min(full_pos), max(full_pos)

firm_rows = "\n".join(
    f"<tr><td>{f['firm_id']}</td><td>{f['report_id']}</td><td class=\"num\">{money(f['revenue'])}</td>"
    f"<td class=\"num\">{pct(f['revenue_share'])}</td><td class=\"num\">{money(f['net_profit'])}</td>"
    f"<td class=\"num\">{pct(f['net_profit_share'])}</td><td class=\"num\">{num(f['profit_margin'])}</td>"
    f"<td class=\"num\">{num(f['loo_aggregate'])}</td><td class=\"num\">{pp(f['loo_delta'])}</td></tr>"
    for f in q2["firms"]
)

miss_rows = "\n".join(
    f"<tr><td>{v['label']}</td><td class=\"num\">{v['count']:,}</td><td class=\"num\">{pct(v['share'])}</td></tr>"
    for v in m.values()
)

html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>2019—2024 年企业经营分析报告｜营业收入与利润率</title>
<style>
:root {{
  --ink: #1c2430; --muted: #5b6775; --line: #d8dee6; --bg: #f5f7fa; --card: #ffffff;
  --accent: #1f4e79; --accent-soft: #e8f0f8; --warn: #8a4b08; --warn-bg: #fff6e8;
}}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--bg); color: var(--ink);
  font-family: "Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", "Source Han Sans SC", sans-serif;
  font-size: 15.5px; line-height: 1.75; }}
.hero {{ background: linear-gradient(135deg, #1f4e79 0%, #2e6b8f 100%); color: #fff; padding: 42px 24px 34px; }}
.hero .wrap {{ max-width: 960px; margin: 0 auto; }}
.kicker {{ margin: 0 0 6px; letter-spacing: .08em; font-size: 13px; opacity: .85; }}
.hero h1 {{ margin: 0 0 8px; font-size: 30px; line-height: 1.3; font-weight: 700; }}
.hero .subtitle {{ margin: 0 0 14px; font-size: 17px; opacity: .95; }}
.hero .meta {{ margin: 0; font-size: 13px; opacity: .88; }}
main {{ max-width: 960px; margin: 0 auto; padding: 26px 20px 40px; }}
.kpis {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin: 0 0 8px; }}
.kpi {{ background: var(--card); border: 1px solid var(--line); border-radius: 10px; padding: 14px 16px; }}
.kpi .v {{ font-size: 24px; font-weight: 700; color: var(--accent); line-height: 1.25; }}
.kpi .l {{ font-size: 12.5px; color: var(--muted); margin-top: 2px; }}
section.card {{ background: var(--card); border: 1px solid var(--line); border-radius: 12px; padding: 24px 26px; margin: 18px 0; }}
h2 {{ margin: 0 0 14px; font-size: 21px; color: var(--accent); border-bottom: 2px solid var(--accent-soft); padding-bottom: 8px; }}
h3 {{ margin: 20px 0 8px; font-size: 16.5px; color: #2b3a4a; }}
p {{ margin: 10px 0; }}
.answer {{ background: var(--accent-soft); border-left: 4px solid var(--accent); padding: 12px 16px; border-radius: 6px; margin: 12px 0 16px; }}
.answer p {{ margin: 6px 0; }}
table {{ border-collapse: collapse; width: 100%; margin: 10px 0 6px; font-size: 14px; }}
th, td {{ border: 1px solid var(--line); padding: 7px 10px; text-align: left; vertical-align: top; }}
th {{ background: #eef2f6; font-weight: 600; }}
td.num, th.num {{ text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }}
table.brief td:first-child {{ width: 58%; color: #2b3a4a; }}
table.brief td:last-child {{ font-weight: 600; }}
.footnote {{ color: var(--muted); font-size: 13px; margin-top: 2px; }}
.figs figure {{ margin: 16px 0 4px; }}
.figs img {{ width: 100%; height: auto; border: 1px solid var(--line); border-radius: 8px; background: #fff; }}
figcaption {{ color: var(--muted); font-size: 13px; margin-top: 6px; }}
.limit-list {{ padding-left: 22px; margin: 10px 0; }}
.limit-list li {{ margin: 7px 0; }}
.callout {{ background: var(--warn-bg); border-left: 4px solid #c98a2e; padding: 11px 15px; border-radius: 6px; color: #4a3413; }}
code {{ background: #f1f4f8; border: 1px solid #e1e7ee; border-radius: 4px; padding: 1px 5px; font-size: 13px; font-family: Consolas, "Courier New", monospace; }}
footer {{ max-width: 960px; margin: 0 auto; padding: 6px 20px 40px; color: var(--muted); font-size: 12.5px; }}
@media (max-width: 760px) {{ .kpis {{ grid-template-columns: repeat(2, 1fr); }} .hero h1 {{ font-size: 24px; }} section.card {{ padding: 18px 16px; }} }}
@media print {{ body {{ background: #fff; font-size: 12px; }} .hero {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }} section.card {{ border: none; padding: 8px 0; break-inside: avoid; }} }}
</style>
</head>
<body>
<header class="hero">
  <div class="wrap">
    <p class="kicker">《经济金融机器学习》个人综合作业 · 第一题　企业经营分析</p>
    <h1>2019—2024 年企业经营分析报告</h1>
    <p class="subtitle">基于清洗与连接后的企业年度表：分布特征、指标算法与样本范围</p>
    <p class="meta">分析样本：{q4['total_firms']:,} 家企业 · {q4['total_records']:,} 条企业年度记录（2019—2024）　|　金额单位：万元　|　数据：课程统一提供的合成教学数据</p>
  </div>
</header>
<main>
  <div class="kpis">
    <div class="kpi"><div class="v">{q4['total_firms']:,}</div><div class="l">企业数（firm_id 去重）</div></div>
    <div class="kpi"><div class="v">{q4['total_records']:,}</div><div class="l">企业年度记录（2019—2024）</div></div>
    <div class="kpi"><div class="v">{money(rev['median'])}</div><div class="l">营业收入中位数（万元）</div></div>
    <div class="kpi"><div class="v">{pct(pm['median'])}</div><div class="l">利润率中位数（{num(pm['median'])}）</div></div>
  </div>

  <section class="card" id="data">
    <h2>01　数据与口径</h2>
    <p>数据为课程统一提供的 2019—2024 年企业合成教学数据，包括企业登记表（<code>enterprise_registry.csv</code>）、企业年度属性表（<code>enterprise_profile.xlsx</code>，含行业、区县、企业类型）以及两批财务报告（<code>financial_batch_1.csv</code>、<code>financial_batch_2.xlsx</code>）。原始文件仅保留在本地 <code>data/</code>，不上传 GitHub。</p>
    <p>处理口径：两批财报清洗后上下拼接为 6,680 行，删除 10 列完全一致的多余副本 1,655 行后得到 <strong>{q4['total_records']:,}</strong> 条企业年度记录（企业年度键唯一）；再以财报为左表依次左连接企业登记表（按 <code>firm_id</code>）和企业年度属性表（按 <code>firm_id</code>、<code>report_year</code>），未匹配记录保持缺失、财报行保留。金额按单位统一为万元；营业收入、资产、负债不得为负，员工数须为非负整数，会计恒等式差额超过 0.03 万元的记录将资产、负债、权益记缺失；缺失一律不填补，亏损或高收入不构成删除理由。</p>
    <table>
      <thead><tr><th>指标</th><th>计算公式</th><th>有效计算条件</th><th class="num">有效记录数</th></tr></thead>
      <tbody>
        <tr><td>利润率</td><td>净利润 ÷ 营业收入</td><td>营业收入 &gt; 0</td><td class="num">{q1['margin_valid']:,}</td></tr>
        <tr><td>资产负债率</td><td>负债 ÷ 资产</td><td>资产 &gt; 0</td><td class="num">4,960</td></tr>
        <tr><td>人均营业收入</td><td>营业收入 ÷ 员工数（万元/人）</td><td>员工数 &gt; 0</td><td class="num">4,799</td></tr>
        <tr><td>营业收入同比增长率</td><td>本年营业收入 ÷ 上年营业收入 − 1</td><td>同一企业相邻上一年度营业收入 &gt; 0</td><td class="num">3,572</td></tr>
      </tbody>
    </table>
    <p class="footnote">利润率、资产负债率、同比增长率以小数保存（0.0825 即 8.25%）；人均营业收入单位为万元/人。</p>
  </section>

  <section class="card" id="q1">
    <h2>02　经营表现：营业收入与利润率的分布特征</h2>
    <div class="answer">
      <p><strong>主要特征：</strong>营业收入呈明显<strong>右偏、长尾分布</strong>——均值 {money(rev['mean'])} 万元明显高于中位数 {money(rev['median'])} 万元（约为其 {q1['revenue_mean_median_ratio']:.2f} 倍），样本标准差 {money(rev['std'])} 万元约为均值的 {rev['std'] / rev['mean']:.2f} 倍，少数高营收企业（如 <code>E000002</code> 各年）把均值抬高；利润率则<strong>集中在约 8% 附近、正负两端分散</strong>——均值 {num(pm['mean'])} 与中位数 {num(pm['median'])} 接近，但 {q1['margin_negative_count']:,} 条（{pct(q1['margin_negative_share'], 1)}）利润率为负，右尾最大值达 {num(pm['max'], 2)}。</p>
    </div>
    <table>
      <thead><tr><th>指标（六年合并）</th><th class="num">有效记录数</th><th class="num">均值</th><th class="num">中位数</th><th class="num">样本标准差</th><th class="num">Q1</th><th class="num">Q3</th><th class="num">最小值</th><th class="num">最大值</th></tr></thead>
      <tbody>
        <tr><td>营业收入（万元）</td><td class="num">{rev['n']:,}</td><td class="num">{money(rev['mean'])}</td><td class="num">{money(rev['median'])}</td><td class="num">{money(rev['std'])}</td><td class="num">{money(rev['q1'])}</td><td class="num">{money(rev['q3'])}</td><td class="num">{money(rev['min'])}</td><td class="num">{money(rev['max'])}</td></tr>
        <tr><td>利润率（小数）</td><td class="num">{pm['n']:,}</td><td class="num">{num(pm['mean'])}</td><td class="num">{num(pm['median'])}</td><td class="num">{num(pm['std'])}</td><td class="num">{num(pm['q1'])}</td><td class="num">{num(pm['q3'])}</td><td class="num">{num(pm['min'])}</td><td class="num">{num(pm['max'], 2)}</td></tr>
      </tbody>
    </table>
    <p class="footnote">样本标准差分母为 n−1；Q1、Q3 采用线性插值。营业收入另有 {q1['revenue_zero_count']} 条为 0（已计入上表），下图中对数刻度仅展示正数 {q1['revenue_positive_count']:,} 条并在图题注明。</p>
    <div class="figs">
      <figure>
        <img src="2026-12-16-revenue_hist_box.png" alt="营业收入直方图与箱形图">
        <figcaption>图 1　营业收入直方图与箱形图（2019—2024 六年合并样本；正数 {q1['revenue_positive_count']:,} 条按对数分箱/对数刻度，另有 {q1['revenue_zero_count']} 条 0 值未在对数轴显示）</figcaption>
      </figure>
      <figure>
        <img src="2026-12-16-profit_margin_hist_box.png" alt="利润率直方图与箱形图">
        <figcaption>图 2　利润率直方图与箱形图（2019—2024 六年合并样本，n={pm['n']:,}）</figcaption>
      </figure>
    </div>
    <p>读图要点：营业收入直方图单峰且右侧长尾，Q1—Q3 仅 {money(rev['q1'])}—{money(rev['q3'])} 万元，而最大值 {money(rev['max'])} 万元（第 99 百分位为 {money(q1['revenue_p99'])} 万元）；箱形图上方有大量离群点。利润率直方图以 8% 附近为峰，左侧负值区间有较多分布（{q1['margin_negative_count']:,} 条，占 {pct(q1['margin_negative_share'], 1)}），>{num(0.5, 1)} 的仅 {q1['margin_gt_0_5_count']} 条、>{num(1, 0)} 的仅 {q1['margin_gt_1_count']} 条；因此“典型企业”应看中位数而不是均值，也不能把利润率概括为“普遍盈利 8%”。</p>
  </section>

  <section class="card" id="q2">
    <h2>03　指标算法：同一批企业的两种利润率</h2>
    <p>按年度和已知行业分组（仅使用利润率有效且行业已知的同一批企业，共 {q2['participants']:,} 条记录、{q2['groups_total']} 组 = 6 年 × 4 个已知行业；利润率有效 {q2['margin_valid']:,} 条中有 {q2['margin_industry_missing']} 条行业缺失未参与分组），其中 {q2['groups_lower']} 组汇总比率利润率低于算术平均、{q2['groups_higher']} 组高于。算术平均利润率是对每家企业等权的简单平均；汇总比率利润率是组内净利润合计 ÷ 营业收入合计，等价于以营业收入为权重的加权平均，大营收企业的利润率主导结果。</p>
    <h3>简表 1　{q2['year']} 年 {q2['industry']}：两种利润率算法对比（企业数 {q2['n']} 家）</h3>
    <table class="brief">
      <tbody>
        <tr><td>企业数（利润率有效的同一批企业）</td><td>{q2['n']} 家</td></tr>
        <tr><td>营业收入合计</td><td>{money(q2['revenue_sum'])} 万元</td></tr>
        <tr><td>净利润合计</td><td>{money(q2['net_profit_sum'])} 万元</td></tr>
        <tr><td>算术平均利润率（各企业利润率的简单平均）</td><td>{num(q2['arithmetic_mean'])}（{pct(q2['arithmetic_mean'])}）</td></tr>
        <tr><td>汇总比率利润率（组内净利润合计 ÷ 营业收入合计）</td><td>{num(q2['aggregate_ratio'])}（{pct(q2['aggregate_ratio'])}）</td></tr>
        <tr><td>差异（汇总比率 − 算术平均）</td><td>{signed4(q2['difference'])}（{pp(q2['difference'])} 个百分点）</td></tr>
      </tbody>
    </table>
    <p>汇总比率为 {pct(q2['aggregate_ratio'])}，比算术平均的 {pct(q2['arithmetic_mean'])} 低 {abs(q2['difference']) * 100:.2f} 个百分点。差异主要来自一家企业：<strong>{f_main['firm_id']}</strong> 的营业收入 {money(f_main['revenue'])} 万元、占组内营收 {pct(f_main['revenue_share'])}，而净利润仅 {money(f_main['net_profit'])} 万元（占组内净利润 {pct(f_main['net_profit_share'])}），利润率仅 {pct(f_main['profit_margin'], 4)}。用留一法（删去该企业后重算汇总比率）：删去 {f_main['firm_id']} 后汇总比率由 {pct(q2['aggregate_ratio'])} 升至 {pct(f_main['loo_aggregate'])}（{pp(f_main['loo_delta'])} 个百分点），接近算术平均 {pct(q2['arithmetic_mean'])}，说明其几乎解释了全部差距。</p>
    <table>
      <thead><tr><th>企业编号</th><th>报告编号</th><th class="num">营业收入（万元）</th><th class="num">占组内营收</th><th class="num">净利润（万元）</th><th class="num">占组内净利润</th><th class="num">利润率</th><th class="num">删去后汇总比率</th><th class="num">变化（百分点）</th></tr></thead>
      <tbody>
{firm_rows}
      </tbody>
    </table>
    <p>其次受影响的是大营收、利润率高于组均值的 <code>{f946['firm_id']}</code>（营收占 {pct(f946['revenue_share'])}，利润率 {pct(f946['profit_margin'])}，删去后 {pp(f946['loo_delta'])} 个百分点）以及高利润率但营收占比仅 {pct(f686['revenue_share'])} 的 <code>{f686['firm_id']}</code>（利润率 {pct(f686['profit_margin'])}，删去后 {pp(f686['loo_delta'])} 个百分点）。结论是<strong>大营收企业（不论利润率高低）对汇总比率影响大，小企业影响微弱</strong>。该差异只是加权方式不同造成的统计口径差异，不能据此推断规模与利润率之间存在因果关系。</p>
  </section>

  <section class="card" id="q3">
    <h2>04　样本范围：全样本与平衡样本的平均营业收入变化</h2>
    <p>全样本每年分别使用当年营业收入非缺失的全部企业；平衡样本只使用两年营业收入均有值的共同企业。差额 = 本年平均营业收入 − 上年平均营业收入（万元）。</p>
    <h3>简表 2　{q3['pair']}：全样本与平衡样本对比（万元）</h3>
    <table class="brief">
      <thead><tr><th>口径</th><th>企业数</th><th class="num">2020 年均值</th><th class="num">2021 年均值</th><th class="num">差额（本年 − 上年）</th></tr></thead>
      <tbody>
        <tr><td>全样本（各年营业收入非缺失的全部企业）</td><td>{q3['full']['n_2020']} → {q3['full']['n_2021']}</td><td class="num">{money(q3['full']['mean_2020'])}</td><td class="num">{money(q3['full']['mean_2021'])}</td><td class="num">{signed(q3['full']['diff'])}</td></tr>
        <tr><td>平衡样本（两年营业收入均有值的共同企业）</td><td>{q3['balanced']['n']}</td><td class="num">{money(q3['balanced']['mean_2020'])}</td><td class="num">{money(q3['balanced']['mean_2021'])}</td><td class="num">{signed(q3['balanced']['diff'])}</td></tr>
      </tbody>
    </table>
    <p>两种口径结论方向相反：全样本从 {money(q3['full']['mean_2020'])} 万元略降到 {money(q3['full']['mean_2021'])} 万元（差额 {signed(q3['full']['diff'])} 万元），看起来略有下降；平衡样本 {q3['balanced']['n']} 家共同企业从 {money(q3['balanced']['mean_2020'])} 万元升到 {money(q3['balanced']['mean_2021'])} 万元（差额 {signed(q3['balanced']['diff'])} 万元），同批企业平均营业收入上升。两者相差 {money(q3['diff_gap'])} 万元。</p>
    <p>原因在样本构成变化：2021 年全样本新增 {q3['only_2021']['n']} 家企业（2020 年无营业收入记录），其 2021 年平均营业收入仅 {money(q3['only_2021']['mean_2021'])} 万元，明显低于共同企业的 {money(q3['balanced']['mean_2021'])} 万元，把 2021 年全样本均值拉低；另有 {q3['only_2020']['n']} 家仅 2020 年有值（2020 年均值 {money(q3['only_2020']['mean_2020'])} 万元）。平衡样本固定同一批 {q3['balanced']['n']} 家企业，只比较这些企业自身的均值变化，因此上升。样本范围（企业进出）会改变甚至反转结论。</p>
    <figure class="figs">
      <img src="2026-12-16-revenue_change_lines.png" alt="相邻年份平均营业收入差额折线图">
      <figcaption>图 3　相邻年份平均营业收入差额（本年 − 上年，万元）：全样本 vs 平衡样本</figcaption>
    </figure>
    <table>
      <thead><tr><th>相邻年份</th><th>全样本企业数（上年 → 本年）</th><th class="num">全样本差额（万元）</th><th>平衡样本企业数</th><th class="num">平衡样本差额（万元）</th></tr></thead>
      <tbody>
{pair_rows}
      </tbody>
    </table>
    <p class="footnote">五年中平衡样本差额全部为正（{money(bal_min)}—{money(bal_max)} 万元）；全样本仅 2020→2021 为负（{signed(q3['full']['diff'])} 万元），其余四年为正（{money(full_pos_min)}—{money(full_pos_max)} 万元）。</p>
  </section>

  <section class="card" id="q4">
    <h2>05　数据局限：现有资料不能支持的判断</h2>
    <table>
      <thead><tr><th>字段</th><th class="num">缺失条数</th><th class="num">占 {q4['total_records']:,} 条比例</th></tr></thead>
      <tbody>
{miss_rows}
      </tbody>
    </table>
    <p>未匹配情况：未匹配登记信息 <strong>{q4['unmatched_registry']['rows']} 条</strong>（{q4['unmatched_registry']['firms']} 家：{"、".join(q4['unmatched_registry']['firm_ids'])}）；未匹配企业年度属性 <strong>{q4['unmatched_attr']['rows']} 条</strong>（{q4['unmatched_attr']['firms']} 家）；<strong>已匹配属性记录但行业字段为空 {q4['matched_industry_blank']} 条</strong>。行业缺失合计 {c_miss['industry']} 条 = 未匹配属性 {q4['unmatched_attr']['rows']} 条 + 已匹配但为空 {q4['matched_industry_blank']} 条，两种口径原因不同，不能混为一谈。利润率有效 {q4['margin_valid']:,} 条（占 {pct(q4['margin_valid_share'])}）；利润率有效且行业已知 {q4['industry_known_margin_valid']:,} 条（占 {pct(q4['industry_known_margin_valid'] / q4['total_records'])}）。</p>
    <div class="callout">现有资料是观测性的合成教学数据，以下判断<b>不能</b>由本报告支持：</div>
    <ul class="limit-list">
      <li><strong>不能把有效样本结果外推为全体企业的真实水平。</strong>缺失并非随机：行业缺失的 {c_miss['industry']} 条由“{q4['unmatched_attr']['firms']} 家企业查不到属性记录（{q4['unmatched_attr']['rows']} 条）”和“匹配到属性但行业为空（{q4['matched_industry_blank']} 条）”构成，{q4['unmatched_registry']['firms']} 家企业连登记信息都缺失（{q4['unmatched_registry']['rows']} 条），营业收入缺失 {c_miss['revenue']} 条（{pct(s_miss['revenue'])}）、净利润缺失 {c_miss['net_profit']} 条（{pct(s_miss['net_profit'])}），且未填补、未加权。因此均值、中位数、亏损占比只描述有效记录的样本，不能断言全体 {q4['total_firms']:,} 家企业各年的真实分布或盈利面。</li>
      <li><strong>不能做行业全覆盖的结构判断。</strong>行业分组只覆盖已知行业的 {q2['participants']:,} 条记录（占全部 {q4['total_records']:,} 条的 {pct(q2['participants'] / q4['total_records'])}）；不能把 4 个已知行业的利润率对比外推到行业未知的 {c_miss['industry']} 条记录，也不能把未匹配属性的企业默认归入任一行业。</li>
      <li><strong>不能判断企业退出、存活与存续期。</strong>退出日期缺失 {c_miss['exit_date']:,} 条（{pct(s_miss['exit_date'])}），按口径表示“暂未记录退出”，不等于存续、也不等于已退出，无法计算退出率或存活率，也不能比较退出与存续企业的经营差异；登记信息（企业名称、成立日期等）对未匹配的 {q4['unmatched_registry']['rows']} 条记录同样缺失。</li>
      <li><strong>不能作因果结论或长期外推。</strong>数据为 2019—2024 年合成教学数据，属观测性数据，未控制混杂因素、没有外生冲击或对照设计。行业利润率两种算法的差异只反映加权方式（大营收企业主导汇总比率）；2020→2021 全样本与平衡样本方向相反只反映企业进出的样本构成变化；组间统计差异与样本均值变化本身不能证明因果关系，也不能把六年趋势外推到 2024 年以后或解读为政策效果。</li>
      <li><strong>不能据极端记录推断总体比例。</strong>{q1['revenue_zero_count']} 条营业收入为 0 以及 {q1['margin_gt_1_count']} 条利润率大于 1 的记录按规则保留（未填补、未删除），但未回源核实其真实性，不能据此推断“零营收企业占比”或“超高利润率企业比例”。</li>
    </ul>
  </section>

  <section class="card" id="repro">
    <h2>06　复现与材料</h2>
    <ul class="limit-list">
      <li>已运行 Notebook：<code>第一题-企业经营分析.ipynb</code>（重启内核后从头到尾顺序执行全部代码，保留表格与图表实际输出）。</li>
      <li>数据文件：<code>outputs/2026-12-16-report_data.json</code> 由 Notebook 第 7 小题代码生成；本报告由 <code>scripts/build_report.py</code> 读取该 JSON 生成。</li>
      <li>核对脚本：<code>scripts/verify_report.py</code> 从企业指标表与覆盖统计结果重新计算关键数值，逐项比对本报告与 JSON，并检查本地图片引用。</li>
      <li>本地图片资源（与本报告同目录）：<code>2026-12-16-revenue_hist_box.png</code>、<code>2026-12-16-profit_margin_hist_box.png</code>、<code>2026-12-16-revenue_change_lines.png</code>。</li>
    </ul>
    <p class="footnote">口径提醒：金额单位为万元；利润率、资产负债率、同比增长率以小数保存；样本标准差分母为 n−1；四分位数为线性插值。原始课程数据仅存本地 <code>data/</code>，不进入仓库与提交材料。</p>
  </section>
</main>
<footer>本报告为《经济金融机器学习》个人综合作业第一题的分析成果，仅作描述性统计说明，不构成因果结论或投资建议。</footer>
</body>
</html>
"""

OUT_PATH.write_text(html, encoding="utf-8")
print("已生成 HTML 报告:", OUT_PATH)
print("文件大小:", OUT_PATH.stat().st_size, "字节")

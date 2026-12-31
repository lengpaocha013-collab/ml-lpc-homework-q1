# 第一题　企业经营分析（机器学习个人综合作业）

> 课程：经济金融机器学习 · 个人综合作业 第一题（20 分）

## 文件入口

| 内容 | 路径 | 说明 |
| --- | --- | --- |
| 作答 Notebook | `第一题-企业经营分析.ipynb` | 从本仓库根目录启动，按第 1—7 小题顺序作答 |
| 项目规则 | `CODEBUDDY.md` | 路径、数据处理要求、结果检查方法、迭代经验约定（参考课件 02） |
| 原始数据 | `data/` | 课程统一提供，仅存本地，不上传 GitHub |
| 结果与报告 | `outputs/` | 清洗结果、指标表、统计表、图表、`2026-12-16-analysis_report.html`（第 7 小题 HTML 分析报告） |
| 报告脚本 | `scripts/build_report.py` | 读取 `outputs/2026-12-16-report_data.json` 生成 HTML 报告 |
| 核对脚本 | `scripts/verify_report.py` | 从结果表重算并与报告、Notebook 输出逐项核对（输出 `logs/2026-12-16-报告核对.txt`） |
| 计划与经验 | `notes/plan.md`、`notes/lessons.md` | 任务清单、迭代经验 |
| 过程记录 | `logs/` | AI 交互与迭代记录 |

## 数据来源

课程统一提供的 2019—2024 年企业合成教学数据（四份，位于 `data/`）：

| 文件 | 内容与连接键 |
| --- | --- |
| `data/financial_batch_1.csv` | 第一批财务报告（2019—2022） |
| `data/financial_batch_2.xlsx` | 第二批财务报告（2021—2024） |
| `data/enterprise_registry.csv` | 企业登记信息（按 `firm_id` 连接） |
| `data/enterprise_profile.xlsx` | 企业年度属性（按 `firm_id`、`report_year` 连接） |

> 四份数据为课程统一提供的合成教学数据，**只保留在本地 `data/`，不上传 GitHub，也不放入提交材料**（`.gitignore` 已忽略 `data/`）。

## 运行方法

1. 环境：Anaconda Python（3.13），依赖 `polars`、`fastexcel`（polars 读取 Excel 的引擎）、`openpyxl`、`matplotlib`、`jupyter`（本机已装；`pandas` 亦可）。
   - 本机路径：`C:\Users\Lenovo\anaconda3\python.exe`
2. 从**本仓库根目录**启动 Jupyter Notebook，打开 `第一题-企业经营分析.ipynb`：

   ```bash
   cd D:\github-lab\ml-lpc-homework-q1
   C:\Users\Lenovo\anaconda3\Scripts\jupyter.exe notebook
   ```

3. 按第 1—7 小题顺序运行全部单元格，保留实际运行输出并保存 Notebook。可用如下命令从头完整重跑（等价于重启内核顺序执行并另存输出）：

   ```bash
   C:\Users\Lenovo\anaconda3\Scripts\jupyter.exe nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=600 "第一题-企业经营分析.ipynb"
   ```

4. 第 7 小题的独立 HTML 分析报告另存到 `outputs/2026-12-16-analysis_report.html`（引用同目录本地图片），由脚本依据 Notebook 第 7 小题写出的 `outputs/2026-12-16-report_data.json` 生成并核对：

   ```bash
   C:\Users\Lenovo\anaconda3\python.exe scripts\build_report.py
   C:\Users\Lenovo\anaconda3\python.exe scripts\verify_report.py
   ```

   核对脚本任一项失败会以非零退出码结束；全部通过输出 `ALL PASS`，记录见 `logs/2026-12-16-报告核对.txt`。

## 目录结构

```text
ml-lpc-homework-q1/
├── README.md
├── CODEBUDDY.md                  # 项目规则文件（参考课件 02）
├── .gitignore                    # 忽略 data/ 等
├── 第一题-企业经营分析.ipynb      # 作答入口
├── data/                         # 课程原始数据（本地保留，不入库）
├── outputs/                      # 另存结果、图表、HTML 分析报告（含 report_data.json）
├── scripts/
│   ├── build_report.py           # 由 report_data.json 生成 HTML 报告
│   └── verify_report.py          # 报告 / Notebook / 结果表逐项核对
├── notes/
│   ├── plan.md                   # 任务清单
│   └── lessons.md                # 迭代经验
└── logs/                         # AI 交互与迭代记录
```

## 本人主要工作

本人主导规则设计与逐项核对，AI 仅辅助编程（Polars 清洗、统计、绘图）与报告脚本生成，关键判断与结论均由本人作出并复核。

### 本人作出的判断与选择

- **清洗边界**：按题面“第 2 小题保留全部业务行、第 3 小题再统一去重”执行，未提前去重；金额按单位统一万元，单位不明则五项金额全记缺失；会计恒等式差额超过 0.03 万元的三条记录置缺失并列核查；亏损与高收入记录不因数值本身删除。
- **连接与键**：6680 行中删除 1655 行完全重复后为 5025 行，核对 `report_id` 与企业年度键唯一后再连接；两次左连接均断言行数不变，未匹配登记 11 行（2 家）、未匹配属性 58 行（51 家）保留为空。
- **指标口径**：同比只取同一企业相邻上一年度（`report_year − 1`）；有效记录数为利润率 4707、资产负债率 4960、人均营收 4799、营收同比 3572。
- **比较分析**：两种利润率用同一批企业比较，2019 年服务业删去 `E000002` 后汇总比率由 6.84% 升至 9.97%（+3.14pp），反映大营收低利润企业的影响；2020→2021 全样本差额 −14.86 万元、平衡样本 687 家 +223.88 万元，差异来自进出样本结构，不作因果结论。
- **抽查**：亏损报告 `REP-E000157-2024-1`、最高营收 `REP-E000002-2022-1` 按 `report_id` 回查原文件，核对原值单位与清洗后万元值，均予保留。

### 本人的核对与修改

- 用 `verify_report.py` 从 parquet/csv 独立重算 50 个关键数值，与 `report_data.json`、Notebook 实际输出、HTML 逐项比对，ALL PASS；`nbconvert` 重启内核顺序执行退出码 0；截图确认报告可打开、三张图正常。
- 修订见 `notes/lessons.md`：纠正提前去重的边界错误；分位数改为显式 linear 插值；修复变量重命名后的 `ColumnNotFoundError`；修正核对脚本阈值与否定句误判；改为 JSON 单一数据源生成报告，避免手工抄数。

### AI 使用范围与把关

AI 辅助编写清洗/统计/绘图代码和报告渲染脚本；本人核定规则边界、解释统计差异、逐项核对数值单位，并独立撰写四问结论。

### 本人的收获、不足与改进打算

- **收获**：做完整的作业后，最大的体会是“先核对口径边界，再动手写代码”。例如第 2 小题题面要求本步保留全部业务行、第 3 小题才统一去重；第 5 小题的分位数插值方式也要先看清。这两处如果照着惯例做，都会返工。
- **不足**：过程中确实出过几处差错：一开始提前去重、分位数用了库默认的 nearest、改列名后漏改引用导致报错、核对脚本的阈值和“不含因果断言”检查写得不严。说明我对细节的自检还不够系统，比较依赖跑完再回头看。
- **改进打算**：以后把“本步做什么、下一步做什么”逐句写进任务说明书；题目指定的参数显式传入；改列名后全文搜旧名；结果核对用独立脚本从原始结果重算，报告用 JSON 单一数据源生成，不手工抄数。

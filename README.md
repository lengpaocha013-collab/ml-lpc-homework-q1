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

> 【待本人填写】说明本人完成的判断、分析、核对与修改，以及 AI 的使用范围与本人把关点。

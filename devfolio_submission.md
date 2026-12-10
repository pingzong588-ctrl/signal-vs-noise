# Devfolio Submission — Signal vs Noise

Copy-paste fields for the Devfolio project page. English first (Devfolio),
then the Chinese translation for the user.

---

## English

**Project title:** Signal vs Noise — Multi-Agent Investment Research System

**Tagline:** Five AI agents that read the news, argue bull vs bear, forecast
30-day prices, hunt manipulation, and build a simulated portfolio — every
claim cited.

**Description:**

Investment research is drowning in noise: hype, rumors, coordinated pumps,
and hot takes that look like signal. Signal vs Noise is a five-agent system
that separates the two — and shows its work.

- **Research Agent** links every news item to its company and scores the
  evidence, with recent news weighted double.
- **Debate Agent** makes bull and bear argue from the *same* evidence. The
  verdict (SIGNAL / MIXED / NOISE) comes from a published scoring rule.
- **Forecast Agent** predicts 30-day prices for all 20 companies with a
  transparent trend + mean-reversion model, a 95% volatility band, and a
  confidence label on every row.
- **Watchdog Agent** flags pump patterns, coordinated news bursts,
  price/volume anomalies — and market shocks, which trigger a full re-run
  and portfolio rebalance.
- **Portfolio Agent** builds a simulated $100,000 portfolio from the names
  that pass every filter, with enforced concentration caps.

Everything lands in a public feed where each verdict cites its source news
items by ID, date and source. **Judges can add a news item live**
(`python rerun.py --news "..." --ticker NVSC`) and watch the whole system
re-run — feed, forecasts, portfolio and watchdog report all update.

Honesty note: the official dataset was only available in the WhatsApp group
and we could not obtain it, so this submission runs on clearly-labelled
synthetic stand-in data (fictional companies, invented prices and news).
The pipeline is built so the real CSVs drop in under the same filenames and
columns with zero code changes. We also publish our out-of-sample forecast
check on the synthetic data — including the misses — instead of hiding it.
All trading is simulated; no real orders are placed.

**Built with:** Python, pandas, NumPy (stdlib + two libraries, no black boxes)

**Feature list (for the Devfolio "features" / highlights):**
1. Five-agent pipeline — research, debate, forecast, watchdog, portfolio
2. Bull-vs-bear debate with a published, auditable scoring rule
3. 30-day forecasts for 20 companies with confidence bands (600 rows)
4. Watchdog that caught a planted pump-and-dump (burst + pump + shock)
5. Live judge tool — add any news item, full re-run in ~1 second
6. Market Shock auto-detection → re-run + portfolio rebalance
7. Public feed — every verdict cited to its source
8. Simulated trading only — no real money, no real orders
9. Real-dataset swap — same filenames/columns, zero code changes
10. Honest backtest published on synthetic data, misses included

---

## 中文翻译（给用户看的）

**项目标题：** Signal vs Noise（信号 vs 噪音）—— 多智能体投资研究系统

**一句话介绍：** 五个 AI 智能体读新闻、多空辩论、预测 30 天股价、抓市场操纵、搭建模拟投资组合——每一条结论都有出处可查。

**项目介绍：**

投资研究淹没在噪音里：炒作、谣言、联合拉盘、看起来像信号的热门观点。Signal vs Noise 是一个五智能体系统，专门把信号和噪音分开——而且全程展示推理过程。

- **研究智能体**：把每条新闻关联到对应公司并打分，近期新闻权重翻倍。
- **辩论智能体**：多头和空头用*同一份*证据辩论，结论（SIGNAL / MIXED / NOISE）来自公开的打分规则。
- **预测智能体**：用透明的趋势+均值回归模型预测 20 家公司未来 30 天股价，每行都有 95% 置信区间和置信度标签。
- **看门狗智能体**：识别拉盘形态、协同新闻爆发、价格/成交量异常——以及市场冲击（触发全流程重跑和组合再平衡）。
- **组合智能体**：从通过全部筛选的股票搭建 10 万美元模拟组合，并执行集中度上限。

所有结果汇总到公开 feed，每条结论都按新闻编号、日期、来源引用出处。**评委可以现场加一条新闻**（`python rerun.py --news "..." --ticker NVSC`），看着整个系统重新跑一遍——feed、预测、组合、看门狗报告全部更新。

诚实说明：官方数据集只在 WhatsApp 群里发布，我们拿不到，所以本次提交用的是明确标注的合成占位数据（虚构公司、虚构价格和新闻）。整个流程设计成官方 CSV 用相同文件名和列名直接替换即可，零代码改动。我们也公开了在合成数据上的样本外预测检验——包括没预测准的部分，而不是藏起来。全部为模拟交易，不下任何真实订单。

**技术栈：** Python、pandas、NumPy（标准库 + 两个库，没有黑盒）

**亮点功能：**
1. 五智能体流水线——研究、辩论、预测、看门狗、组合
2. 多空辩论 + 公开可审计的打分规则
3. 20 家公司 30 天预测，带置信区间（600 行）
4. 看门狗抓住了预设的拉盘出货案例（新闻爆发 + 拉盘 + 市场冲击）
5. 评委现场工具——加任意新闻，约 2 秒全流程重跑
6. 市场冲击自动检测 → 重跑 + 组合再平衡
7. 公开 feed——每条结论都有来源引用
8. 纯模拟交易——不涉及真钱、不下真单
9. 真实数据集可直接替换——相同文件名/列名，零代码改动
10. 公开合成数据回测结果，包括预测失误

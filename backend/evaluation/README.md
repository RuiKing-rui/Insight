# Insight 无依据陈述离线评测

该目录比较两个受控系统：

- `baseline`：冻结证据 → 当前 Writer，一次生成后结束。
- `insight`：冻结证据 → 当前 Writer → 当前 Reviewer；`FAIL` 时携带 critique 重写，最多审查三次。

两者使用同一问题、同一证据和同一个 Writer。评测刻意绕过在线检索，以隔离 Reviewer
闭环的影响。生产图中的 Planner 和 Researcher 不参与这个主实验；端到端检索质量应单独评测。

## 指标

Judge 将报告拆成原子陈述，并只依据冻结证据标记：

- `SUPPORTED`：证据直接支持，且必须给出证据 ID。
- `UNSUPPORTED`：证据未提及、只部分支持、与证据冲突或需要外部知识补全。
- `NOT_FACTUAL`：标题、纯建议、价值判断等，不进入分母。

```text
UCR = UNSUPPORTED / (SUPPORTED + UNSUPPORTED)
绝对下降 = UCR_baseline - UCR_Insight
相对下降率 = 绝对下降 / UCR_baseline
```

同时输出 micro、macro、逐报告配对差和 10,000 次 paired bootstrap 95% 置信区间。

## 运行

在已经安装 `backend/requirements.txt` 的后端环境中执行：

```bash
cd backend
pip install -r requirements-eval.txt

# 先验证不调用模型的代码、数据与公式
python -m unittest discover -s evaluation/tests -v
python -m evaluation.run demo

# 生成两个系统的报告；默认每个 case 重复三次
python -m evaluation.run generate --repeats 3

# 根据冻结证据拆分并判定每条事实
python -m evaluation.run judge

# 完全离线：只读取缓存标注并重新计算
python -m evaluation.run report --score-only

# 或在具备模型配置时一条命令执行完整流水线
python -m evaluation.run pipeline --repeats 3
```

结果位于 `evaluation/artifacts/`：

- `runs.jsonl`：baseline/Insight 原始报告、审查次数和耗时。
- `judgments.jsonl`：逐报告的原子陈述与证据判定。
- `summary.json`：机器可读汇总。
- `report.md`：核心结果和下降数值。

`demo` 使用人工构造的标签，只验证流水线，不能作为项目效果数据。

## 实验要求

1. baseline 与 Insight 必须使用相同的 `grounding_cases.jsonl`。
2. 不要把 `demo` 数字写成实测提升。
3. 至少运行三次，以减弱当前 Writer `temperature=0.7` 带来的随机波动。
4. 在正式报告中人工复核随机抽取的 Judge 标注，尤其是 `UNSUPPORTED`。
5. Judge 当前复用项目的 smart 模型，存在同源模型偏差；严谨实验应更换独立 Judge，或由两名人工标注者复核。

## 解释边界

本实验回答的是：“在相同证据下，当前 Reviewer 闭环是否降低无依据陈述占比？”
它不直接回答检索召回率、事实是否符合真实世界、引用 URL 是否正确，也不把响应完整性与事实忠实度混为一个指标。

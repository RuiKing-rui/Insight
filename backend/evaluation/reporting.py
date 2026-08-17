from __future__ import annotations

from typing import Any


def _pct(value: float | None) -> str:
    return "N/A" if value is None else f"{value * 100:.2f}%"


def markdown_report(metrics: dict[str, Any], demo: bool = False) -> str:
    baseline = metrics["systems"]["baseline"]
    insight = metrics["systems"]["insight"]
    comparison = metrics["comparison"]
    ci = comparison["paired_macro_drop_95_ci"]
    ci_text = "N/A" if ci is None else f"[{_pct(ci[0])}, {_pct(ci[1])}]"
    warning = (
        "> **演示数据，不是 Insight 实测结果。** 这里只验证评测计算和报告流水线。\n\n"
        if demo
        else ""
    )
    return f"""# Insight 无依据陈述离线评测

{warning}## 核心结果

| 指标 | Linear baseline | Insight |
|---|---:|---:|
| 报告数 | {baseline['reports']} | {insight['reports']} |
| 可验证事实数 | {baseline['factual_claims']} | {insight['factual_claims']} |
| 无依据事实数 | {baseline['unsupported_claims']} | {insight['unsupported_claims']} |
| Micro UCR | {_pct(baseline['micro_ucr'])} | {_pct(insight['micro_ucr'])} |
| Macro UCR | {_pct(baseline['macro_ucr'])} | {_pct(insight['macro_ucr'])} |

- 绝对下降：{_pct(comparison['absolute_drop'])}（百分点）
- 相对下降率：{_pct(comparison['relative_drop'])}
- 配对 Macro 下降：{_pct(comparison['paired_macro_drop'])}
- 配对 Bootstrap 95% CI：{ci_text}
- 有效配对问题数：{comparison['paired_cases']}
- 有效配对报告数：{comparison['paired_reports']}

## 口径

UCR = UNSUPPORTED / (SUPPORTED + UNSUPPORTED)。标题、纯建议和价值判断等
NOT_FACTUAL 内容不进入分母。正数表示 Insight 的无依据陈述占比较 baseline 下降，负数表示变差。
"""

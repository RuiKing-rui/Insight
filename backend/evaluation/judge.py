from __future__ import annotations

import json
from typing import Any

from evaluation.schemas import ClaimJudgment, JudgmentSet, SystemRun


JUDGE_PROMPT = """你是事实忠实度评测员。你只能依据给定证据判断报告，不得使用外部知识。

任务：
1. 把报告拆成最小的、可独立核验的原子陈述；一句中有多个事实时必须拆开。
2. 标题、纯建议、价值判断、问题复述等标为 NOT_FACTUAL。
3. 给定证据能够直接蕴含该陈述时标为 SUPPORTED，并列出证据 ID。
4. 证据没有提到、仅部分支持、与证据矛盾，或需要外部知识补全时，严格标为 UNSUPPORTED。
5. 不要因为陈述听起来合理就判为支持。

问题：
{query}

证据：
{evidence}

待评报告：
{report}

只返回合法 JSON，不要 Markdown：
{{"claims":[{{"claim":"原子陈述","verdict":"SUPPORTED|UNSUPPORTED|NOT_FACTUAL","evidence_ids":["E1"],"reason":"简短理由"}}]}}
"""


def _clean_json_text(text: str) -> str:
    cleaned = (text or "").strip().replace("```json", "").replace("```", "").strip()
    left = cleaned.find("{")
    right = cleaned.rfind("}")
    if left >= 0 and right > left:
        return cleaned[left : right + 1]
    return cleaned


def parse_judgment(raw: str, run: SystemRun) -> JudgmentSet:
    value = json.loads(_clean_json_text(raw))
    raw_claims = value.get("claims")
    if not isinstance(raw_claims, list) or not raw_claims:
        raise ValueError("judge response must contain a non-empty claims list")
    claims = [ClaimJudgment.from_dict(item) for item in raw_claims]
    valid_ids = {item.id for item in run.evidence}
    for claim in claims:
        unknown = set(claim.evidence_ids) - valid_ids
        if unknown:
            raise ValueError(f"judge cited unknown evidence ids: {sorted(unknown)}")
        if claim.verdict == "SUPPORTED" and not claim.evidence_ids:
            raise ValueError("SUPPORTED claim must cite at least one evidence id")
    return JudgmentSet(
        case_id=run.case_id,
        system=run.system,
        run_id=run.run_id,
        claims=claims,
    )


def _format_run_evidence(run: SystemRun) -> str:
    return "\n\n".join(
        f"[{item.id}] {item.title}\n{item.content}" for item in run.evidence
    )


def judge_run(run: SystemRun, llm: Any | None = None) -> JudgmentSet:
    if llm is None:
        from app.utils.llm import get_llm

        llm = get_llm(model_type="smart")
    prompt = JUDGE_PROMPT.format(
        query=run.query,
        evidence=_format_run_evidence(run),
        report=run.report,
    )
    first = llm.invoke(prompt).content
    try:
        return parse_judgment(first, run)
    except (json.JSONDecodeError, TypeError, ValueError) as first_error:
        retry = llm.invoke(
            prompt
            + "\n上一次输出无法通过校验。请重新逐条检查，并且只输出符合指定结构的合法 JSON。"
        ).content
        try:
            return parse_judgment(retry, run)
        except (json.JSONDecodeError, TypeError, ValueError) as retry_error:
            raise ValueError(
                f"judge output invalid after retry: first={first_error}; retry={retry_error}"
            ) from retry_error

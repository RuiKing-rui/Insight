from __future__ import annotations

import argparse
import sys
from pathlib import Path

from evaluation.dataset import DEFAULT_DATASET, load_cases
from evaluation.io_utils import read_jsonl, write_json, write_jsonl
from evaluation.metrics import calculate_metrics
from evaluation.reporting import markdown_report
from evaluation.schemas import JudgmentSet, SystemRun


ROOT = Path(__file__).parent
DEFAULT_ARTIFACTS = ROOT / "artifacts"
DEFAULT_RUNS = DEFAULT_ARTIFACTS / "runs.jsonl"
DEFAULT_JUDGMENTS = DEFAULT_ARTIFACTS / "judgments.jsonl"
DEMO_JUDGMENTS = ROOT / "data" / "demo_judgments.jsonl"


def generate(dataset: Path, output: Path, repeats: int) -> None:
    from evaluation.systems import run_baseline, run_insight

    cases = load_cases(dataset)
    rows = []
    total = len(cases) * repeats * 2
    completed = 0
    for run_id in range(1, repeats + 1):
        for case in cases:
            for runner in (run_baseline, run_insight):
                result = runner(case, run_id)
                rows.append(result.to_dict())
                completed += 1
                print(f"[{completed}/{total}] {result.system} {case.id}", flush=True)
    write_jsonl(output, rows)
    print(f"生成结果已写入 {output}")


def judge(runs_path: Path, output: Path) -> None:
    from evaluation.judge import judge_run

    runs = [SystemRun.from_dict(row) for row in read_jsonl(runs_path)]
    rows = []
    for index, run in enumerate(runs, start=1):
        result = judge_run(run)
        rows.append(result.to_dict())
        print(f"[{index}/{len(runs)}] judged {run.system} {run.case_id}", flush=True)
    write_jsonl(output, rows)
    print(f"Judge 结果已写入 {output}")


def report(
    judgments_path: Path,
    runs_path: Path | None,
    output_dir: Path,
    demo: bool,
) -> None:
    judgments = [JudgmentSet.from_dict(row) for row in read_jsonl(judgments_path)]
    runs = None
    if runs_path is not None and runs_path.exists():
        runs = [SystemRun.from_dict(row) for row in read_jsonl(runs_path)]
    metrics = calculate_metrics(judgments, runs)
    output_dir.mkdir(parents=True, exist_ok=True)
    write_json(output_dir / "summary.json", metrics)
    markdown = markdown_report(metrics, demo=demo)
    (output_dir / "report.md").write_text(markdown, encoding="utf-8")
    print(markdown)
    print(f"报告已写入 {output_dir}")


def parser() -> argparse.ArgumentParser:
    cli = argparse.ArgumentParser(description="Insight unsupported-claim offline evaluation")
    sub = cli.add_subparsers(dest="command", required=True)

    generate_cmd = sub.add_parser("generate", help="generate baseline and Insight reports")
    generate_cmd.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    generate_cmd.add_argument("--output", type=Path, default=DEFAULT_RUNS)
    generate_cmd.add_argument("--repeats", type=int, default=3)

    judge_cmd = sub.add_parser("judge", help="judge cached reports against frozen evidence")
    judge_cmd.add_argument("--runs", type=Path, default=DEFAULT_RUNS)
    judge_cmd.add_argument("--output", type=Path, default=DEFAULT_JUDGMENTS)

    report_cmd = sub.add_parser("report", help="calculate metrics without model calls")
    report_cmd.add_argument("--judgments", type=Path, default=DEFAULT_JUDGMENTS)
    report_cmd.add_argument("--runs", type=Path, default=DEFAULT_RUNS)
    report_cmd.add_argument("--output-dir", type=Path, default=DEFAULT_ARTIFACTS)
    report_cmd.add_argument(
        "--score-only",
        action="store_true",
        help="explicitly document that this command performs no model or network calls",
    )

    pipeline_cmd = sub.add_parser("pipeline", help="generate, judge, and report in one command")
    pipeline_cmd.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    pipeline_cmd.add_argument("--repeats", type=int, default=3)
    pipeline_cmd.add_argument("--output-dir", type=Path, default=DEFAULT_ARTIFACTS)

    demo_cmd = sub.add_parser("demo", help="validate reporting with labelled demo data")
    demo_cmd.add_argument("--output-dir", type=Path, default=DEFAULT_ARTIFACTS / "demo")
    return cli


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    if args.command == "generate":
        if args.repeats < 1:
            raise ValueError("--repeats must be at least 1")
        generate(args.dataset, args.output, args.repeats)
    elif args.command == "judge":
        judge(args.runs, args.output)
    elif args.command == "report":
        report(args.judgments, args.runs, args.output_dir, demo=False)
    elif args.command == "demo":
        report(DEMO_JUDGMENTS, None, args.output_dir, demo=True)
    elif args.command == "pipeline":
        if args.repeats < 1:
            raise ValueError("--repeats must be at least 1")
        runs_path = args.output_dir / "runs.jsonl"
        judgments_path = args.output_dir / "judgments.jsonl"
        generate(args.dataset, runs_path, args.repeats)
        judge(runs_path, judgments_path)
        report(judgments_path, runs_path, args.output_dir, demo=False)
    else:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

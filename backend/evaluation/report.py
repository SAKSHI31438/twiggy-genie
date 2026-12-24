
import json
from pathlib import Path
from datetime import datetime, timezone


def generate_report(results: list[dict], metrics: dict):
    report_dir = Path("reports")
    report_dir.mkdir(parents=True, exist_ok=True)

    total_intents = len(results)

    infrastructure_errors = [
        item for item in results
        if item.get("infrastructure_error", False)
    ]

    evaluated_results = [
        item for item in results
        if not item.get("infrastructure_error", False)
    ]

    successful_tasks = sum(
        1 for item in evaluated_results
        if item.get("success", False)
    )

    failed_tasks = len(evaluated_results) - successful_tasks
    evaluated_count = len(evaluated_results)
    infrastructure_count = len(infrastructure_errors)

    # Recalculate from actual evaluated results.
    success_rate = (
        round(successful_tasks / evaluated_count * 100, 2)
        if evaluated_count else None
    )

    violations = sum(
        len(item.get("violations", []))
        for item in evaluated_results
    )

    tool_call_values = [
        item["tool_calls"]
        for item in evaluated_results
        if item.get("tool_calls") is not None
    ]

    latency_values = [
        item["latency_seconds"]
        for item in evaluated_results
        if item.get("latency_seconds") is not None
    ]

    average_tool_calls = (
        round(sum(tool_call_values) / len(tool_call_values), 2)
        if tool_call_values else None
    )

    average_latency = (
        round(sum(latency_values) / len(latency_values), 2)
        if latency_values else None
    )

    # final_metrics = {
    #     "total_intents": total_intents,
    #     "evaluated_intents": evaluated_count,
    #     "successful_tasks": successful_tasks,
    #     "failed_tasks": failed_tasks,
    #     "infrastructure_errors": infrastructure_count,
    #     "not_evaluated_intents": infrastructure_count,
    #     "task_success_rate": success_rate,
    #     "constraint_violations": violations,
    #     "average_tool_calls": average_tool_calls,
    #     "average_latency_seconds": average_latency,
    # }
    final_metrics = metrics

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "metrics": final_metrics,
        "results": results,
        "api_cost_estimate": None,
        "api_cost_note": (
            "Not available unless actual model token usage and "
            "applicable pricing are captured."
        ),
    }

    json_path = report_dir / "evaluation_results.json"

    with json_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    def display(value, suffix=""):
        return f"{value}{suffix}" if value is not None else "N/A"

    lines = [
        "# Twiggy Genie – Evaluation Report",
        "",
        f"Generated: {report['generated_at']}",
        "",
        "## Overall Metrics",
        "",
        f"- Total intents attempted: {total_intents}",
        f"- Intents evaluated: {evaluated_count}",
        f"- Successful tasks: {successful_tasks}",
        f"- Failed tasks: {failed_tasks}",
        f"- Infrastructure errors: {infrastructure_count}",
        f"- Not evaluated: {infrastructure_count}",
        f"- Task success rate: {display(success_rate, '%')}",
        f"- Constraint violations: {violations}",
        f"- Average tool calls: {display(average_tool_calls)}",
        f"- Average latency: {display(average_latency, ' seconds')}",
        "- API cost: Not measured",
        "",
        "## Individual Intent Results",
        "",
        "| Intent | Status | Tool Calls | Latency (s) | Violations |",
        "|---|---|---:|---:|---|",
    ]

    for item in results:
        if item.get("infrastructure_error", False):
            status = "INFRA_ERROR"
        elif item.get("success", False):
            status = "PASS"
        else:
            status = "FAIL"

        tool_calls = item.get("tool_calls")
        latency = item.get("latency_seconds")
        violation_text = "; ".join(
            item.get("violations", [])
        ) or "None"

        lines.append(
            f"| {item.get('intent_id', 'N/A')} | {status} | "
            f"{display(tool_calls)} | "
            f"{display(latency)} | "
            f"{violation_text} |"
        )

    lines.extend([
        "",
        "## Failure Details",
        "",
    ])

    failures = [
        item for item in results
        if not item.get("success", False)
        and not item.get("infrastructure_error", False)
    ]

    if not failures:
        lines.append("No evaluated task failures in this run.")
    else:
        for item in failures:
            lines.extend([
                f"### Intent {item.get('intent_id', 'N/A')}",
                f"- Message: {item.get('message', '')}",
                f"- Violations: {', '.join(item.get('violations', [])) or 'None'}",
                f"- Error: {item.get('error') or 'No execution error recorded'}",
                "",
            ])

    lines.extend([
        "",
        "## Infrastructure Error Details",
        "",
    ])

    if not infrastructure_errors:
        lines.append("No infrastructure errors recorded.")
    else:
        for item in infrastructure_errors:
            lines.extend([
                f"### Intent {item.get('intent_id', 'N/A')}",
                f"- Message: {item.get('message', '')}",
                f"- Error: {item.get('error') or 'Infrastructure error'}",
                "",
            ])

    lines.extend([
        "",
        "## Cost Measurement",
        "",
        report["api_cost_note"],
        "",
        "## Notes",
        "",
        "- Infrastructure errors are excluded from task success-rate calculations.",
        "- INFRA_ERROR means the intent could not be evaluated due to an external service or infrastructure issue.",
        "- PASS and FAIL represent evaluated task outcomes.",
        "- N/A means no valid measurement was available.",
        "- Only measured results are included.",
    ])

    markdown_path = report_dir / "evaluation_report.md"
    markdown_path.write_text(
        "\n".join(lines),
        encoding="utf-8"
    )

    print(f"JSON report created: {json_path.resolve()}")
    print(f"Markdown report created: {markdown_path.resolve()}")

    print("\nFinal Evaluation Metrics")
    print("------------------------")
    for key, value in final_metrics.items():
        print(f"{key}: {value}")


from statistics import mean


def calculate_metrics(results: list[dict]) -> dict:
    total = len(results)

    infrastructure_failures = [
        result for result in results
        if result.get("infrastructure_error", False)
    ]

    evaluated_results = [
        result for result in results
        if not result.get("infrastructure_error", False)
    ]

    evaluated_total = len(evaluated_results)

    successful_results = [
        result for result in evaluated_results
        if result.get("success", False)
    ]

    failed_results = [
        result for result in evaluated_results
        if not result.get("success", False)
    ]

    tool_calls = [
        result.get("tool_calls")
        for result in evaluated_results
        if isinstance(result.get("tool_calls"), (int, float))
    ]

    latencies = [
        result.get("latency_seconds")
        for result in evaluated_results
        if isinstance(result.get("latency_seconds"), (int, float))
    ]

    violations = sum(
        len(result.get("violations", []))
        for result in evaluated_results
    )

    return {
        "total_intents": total,
        "evaluated_intents": evaluated_total,
        "infrastructure_errors": len(infrastructure_failures),
        "not_evaluated_intents": len(infrastructure_failures),
        "successful_tasks": len(successful_results),
        "failed_tasks": len(failed_results),
        "task_success_rate": (
            round(len(successful_results) / evaluated_total * 100, 2)
            if evaluated_total else None
        ),
        "constraint_violations": violations,
        "average_tool_calls": (
            round(mean(tool_calls), 2) if tool_calls else None
        ),
        "average_latency_seconds": (
            round(mean(latencies), 2) if latencies else None
        ),
        "api_cost_estimate": None,
    }

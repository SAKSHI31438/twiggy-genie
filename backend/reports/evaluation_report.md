# Twiggy Genie – Evaluation Report

Generated: 2026-12-24T07:04:32.376063+00:00

## Overall Metrics

- Total intents attempted: 1
- Intents evaluated: 0
- Successful tasks: 0
- Failed tasks: 0
- Infrastructure errors: 1
- Not evaluated: 1
- Task success rate: N/A
- Constraint violations: 0
- Average tool calls: N/A
- Average latency: N/A
- API cost: Not measured

## Individual Intent Results

| Intent | Status | Tool Calls | Latency (s) | Violations |
|---|---|---:|---:|---|
| 1 | INFRA_ERROR | 0 | 2.608 | None |

## Failure Details

No evaluated task failures in this run.

## Infrastructure Error Details

### Intent 1
- Message: order something spicy under 300 that arrives in 30 minutes, no peanuts, I am vegetarian
- Error: Error code: 429 - {'error': {'message': 'Rate limit reached for model `openai/gpt-oss-120b` in organization `org_01kpkaad5zffxbzb69kjp94z55` service tier `on_demand` on requests per day (RPD): Limit 100, Used 100, Requested 1. Please try again in 14m24s. Need more tokens? Upgrade to Dev Tier today at https://console.groq.com/settings/billing', 'type': 'requests', 'code': 'rate_limit_exceeded'}}


## Cost Measurement

Not available unless actual model token usage and applicable pricing are captured.

## Notes

- Infrastructure errors are excluded from task success-rate calculations.
- INFRA_ERROR means the intent could not be evaluated due to an external service or infrastructure issue.
- PASS and FAIL represent evaluated task outcomes.
- N/A means no valid measurement was available.
- Only measured results are included.
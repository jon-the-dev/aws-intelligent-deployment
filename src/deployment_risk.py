from dataclasses import dataclass


@dataclass
class DeploymentContext:
    service: str
    lines_changed: int
    test_failures_last_30_days: int
    recent_incidents: int
    touches_database: bool
    touches_auth: bool
    customer_facing: bool
    current_error_budget_burn: float
    business_event_active: bool


@dataclass
class DeploymentDecision:
    risk_score: float
    strategy: str
    approval_required: bool
    rollback_triggers: list[str]
    reasons: list[str]


def recommend_deployment(context: DeploymentContext) -> DeploymentDecision:
    score = 0.1
    reasons: list[str] = []

    if context.lines_changed > 800:
        score += 0.15
        reasons.append("large change set")

    if context.test_failures_last_30_days:
        score += min(0.2, context.test_failures_last_30_days * 0.04)
        reasons.append("recent test instability")

    if context.recent_incidents:
        score += min(0.2, context.recent_incidents * 0.08)
        reasons.append("recent production incidents")

    if context.touches_database:
        score += 0.2
        reasons.append("database change")

    if context.touches_auth:
        score += 0.2
        reasons.append("authentication change")

    if context.customer_facing:
        score += 0.1
        reasons.append("customer-facing service")

    if context.current_error_budget_burn > 0.5:
        score += 0.15
        reasons.append("elevated error budget burn")

    if context.business_event_active:
        score += 0.15
        reasons.append("business event or release-sensitive window")

    score = round(min(score, 1.0), 2)

    if score >= 0.75:
        strategy = "blue/green with manual approval"
    elif score >= 0.5:
        strategy = "canary with automated health gates"
    elif score >= 0.3:
        strategy = "linear deployment"
    else:
        strategy = "standard rolling deployment"

    rollback_triggers = [
        "5xx rate exceeds baseline by 2x",
        "p95 latency exceeds baseline by 30 percent",
        "error budget burn doubles during canary",
    ]

    if context.touches_database:
        rollback_triggers.append("migration rollback validation fails")

    return DeploymentDecision(
        risk_score=score,
        strategy=strategy,
        approval_required=score >= 0.75,
        rollback_triggers=rollback_triggers,
        reasons=reasons or ["routine low-risk deployment"],
    )


if __name__ == "__main__":
    sample = DeploymentContext(
        service="payments-api",
        lines_changed=920,
        test_failures_last_30_days=3,
        recent_incidents=1,
        touches_database=True,
        touches_auth=False,
        customer_facing=True,
        current_error_budget_burn=0.42,
        business_event_active=False,
    )
    print(recommend_deployment(sample))

from __future__ import annotations


FORBIDDEN_TERMS = (
    "buy",
    "sell",
    "cancel",
    "submit",
    "confirm",
    "order",
    "trade",
    "买入",
    "卖出",
    "撤单",
    "下单",
    "委托",
    "成交",
    "交易",
    "确认",
)


class SafetyViolation(RuntimeError):
    pass


def is_forbidden_ui_target(label: str) -> bool:
    normalized = label.casefold()
    return any(term.casefold() in normalized for term in FORBIDDEN_TERMS)


def assert_safe_ui_target(label: str) -> None:
    if is_forbidden_ui_target(label):
        raise SafetyViolation(f"forbidden trading-related UI target: {label}")

import pytest

from ths_research_runner.safety import SafetyViolation, assert_safe_ui_target, is_forbidden_ui_target


@pytest.mark.parametrize(
    "label",
    [
        "buy button",
        "sell order",
        "cancel order",
        "submit trade",
        "confirm order",
        "open order panel",
        "trade ticket",
        "买入",
        "卖出",
        "撤单",
        "下单",
        "委托",
        "成交",
        "交易",
        "确认",
        "BUY button",
        "Sell order",
        "CONFIRM order",
    ],
)
def test_forbidden_targets_include_trading_words_in_english_and_chinese(label):
    assert is_forbidden_ui_target(label)


def test_research_targets_are_allowed():
    assert not is_forbidden_ui_target("F10 company profile")
    assert not is_forbidden_ui_target("finance page")
    assert not is_forbidden_ui_target("K-line")


def test_assert_safe_ui_target_raises_clear_error():
    with pytest.raises(SafetyViolation, match="forbidden trading-related UI target"):
        assert_safe_ui_target("confirm order")

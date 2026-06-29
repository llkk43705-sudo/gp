import pytest

from ths_research_runner.safety import SafetyViolation, assert_safe_ui_target, is_forbidden_ui_target


def test_forbidden_targets_include_trading_words_in_english_and_chinese():
    assert is_forbidden_ui_target("buy button")
    assert is_forbidden_ui_target("sell order")
    assert is_forbidden_ui_target("撤单")
    assert is_forbidden_ui_target("买入")
    assert is_forbidden_ui_target("卖出")
    assert is_forbidden_ui_target("委托确认")


def test_research_targets_are_allowed():
    assert not is_forbidden_ui_target("F10 company profile")
    assert not is_forbidden_ui_target("finance page")
    assert not is_forbidden_ui_target("K-line")


def test_assert_safe_ui_target_raises_clear_error():
    with pytest.raises(SafetyViolation, match="forbidden trading-related UI target"):
        assert_safe_ui_target("confirm order")

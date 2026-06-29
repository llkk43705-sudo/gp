from ths_research_runner.cli import main


def test_cli_placeholder_returns_nonzero_and_prints_message(capsys):
    assert main([]) == 1

    captured = capsys.readouterr()
    assert "not yet implemented" in captured.err

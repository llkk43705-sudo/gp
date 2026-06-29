from pathlib import Path

import pandas as pd
import pytest
from openpyxl import Workbook

from ths_research_runner.input_loader import InputValidationError, load_stock_records
from ths_research_runner.models import StockRecord


def test_load_csv_requires_code_column(tmp_path: Path):
    path = tmp_path / "stocks.csv"
    path.write_text("name\nPing An Bank\n", encoding="utf-8")

    with pytest.raises(InputValidationError, match="missing required column: code"):
        load_stock_records(path)


def test_load_csv_normalizes_code_name_and_note(tmp_path: Path):
    path = tmp_path / "stocks.csv"
    path.write_text("code,name,note\n000001,Ping An Bank,watch\n", encoding="utf-8")

    assert load_stock_records(path) == [
        StockRecord(code="000001", name="Ping An Bank", note="watch")
    ]


def test_load_xlsx_preserves_leading_zero_code(tmp_path: Path):
    path = tmp_path / "stocks.xlsx"
    pd.DataFrame([{"code": "000001", "name": "Ping An Bank"}]).to_excel(path, index=False)

    assert load_stock_records(path) == [
        StockRecord(code="000001", name="Ping An Bank", note="")
    ]


def test_load_xlsx_preserves_zero_padded_numeric_code_format(tmp_path: Path):
    path = tmp_path / "stocks.xlsx"
    workbook = Workbook()
    sheet = workbook.active
    sheet["A1"] = "code"
    sheet["A2"] = 1
    sheet["A2"].number_format = "000000"
    workbook.save(path)

    assert load_stock_records(path)[0].code == "000001"


def test_load_rejects_blank_code_rows(tmp_path: Path):
    path = tmp_path / "stocks.csv"
    path.write_text("code,name\n,Blank\n", encoding="utf-8")

    with pytest.raises(InputValidationError, match="row 2 has blank code"):
        load_stock_records(path)


def test_load_rejects_unsupported_file_type(tmp_path: Path):
    path = tmp_path / "stocks.txt"
    path.write_text("code\n600519\n", encoding="utf-8")

    with pytest.raises(InputValidationError, match="unsupported input file type"):
        load_stock_records(path)

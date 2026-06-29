# THS Research Runner

Local batch research assistant for the macOS Tonghuashun desktop client.

This tool reads an Excel or CSV stock list, opens non-trading research pages in
Tonghuashun, captures screenshots, and writes a summary workbook.

## Development install

```bash
python -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
```

## Input file format

Use a CSV, XLSX, or XLSM file with a required `code` column and optional `name`
and `note` columns.

```csv
code,name,note
600519,Moutai,example
000001,Ping An Bank,example
```

## Run with the fake controller

The fake controller writes placeholder screenshots and a summary workbook without
opening Tonghuashun.

```bash
ths-research-runner run --input stocks.csv --output outputs/demo --controller fake
```

If `--output` is omitted, results are written under `outputs/YYYY-MM-DD_HHMM`.

## Calibrate

Write an editable default calibration config/template:

```bash
ths-research-runner calibrate --config .ths_research_runner/config.json
```

This command is a first-pass setup helper, not a complete calibration wizard.
After writing the template, manually edit the search box, research page targets,
and screenshot region coordinates for your display before using the macOS
controller.

## Run with the macOS controller

Use the macOS controller with an explicit calibration file:

```bash
ths-research-runner run \
  --input stocks.xlsx \
  --output outputs/live \
  --config .ths_research_runner/config.json \
  --controller mac
```

## macOS controller status

The macOS controller verifies `/Applications/同花顺.app`, launches or focuses it,
clicks the calibrated search box, enters a stock code, clicks calibrated research
page targets, and captures the calibrated screenshot region.

The controller only uses labels from the approved research page sequence and
passes every label through the safety checker before clicking.

## Safety note

This project is limited to non-trading research automation. It must not automate
buy, sell, cancel, submit, confirm, order, or trade actions.

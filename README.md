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

Write a default calibration config:

```bash
ths-research-runner calibrate --config .ths_research_runner/config.json
```

## Run with the macOS controller

Use the macOS controller with an explicit calibration file:

```bash
ths-research-runner run \
  --input stocks.xlsx \
  --output outputs/live \
  --config .ths_research_runner/config.json \
  --controller mac
```

## Safety note

This project is limited to non-trading research automation. It must not automate
buy, sell, cancel, submit, confirm, order, or trade actions.

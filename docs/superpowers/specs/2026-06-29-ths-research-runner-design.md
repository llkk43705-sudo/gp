# THS Research Runner Design

## Goal

Build a local research workflow tool that lets Codex help operate the installed
Tonghuashun desktop client at `/Applications/同花顺.app` for batch stock research.
The tool reads an Excel or CSV input file, opens each stock in Tonghuashun,
captures agreed research pages, and writes a summary workbook with status and
artifact paths.

The first version is limited to research assistance. It must not enter trading
workflows, click order buttons, submit orders, cancel orders, or confirm any
transaction-related action.

## Scope

In scope:

- Read a `.xlsx` or `.csv` file containing stocks to process.
- Require a `code` column and accept optional `name` and `note` columns.
- Launch or focus the Tonghuashun macOS client.
- Search for each stock by code.
- Capture these pages for each stock:
  - Individual stock home page.
  - K-line page.
  - F10 or company profile page.
  - Finance page.
- Save screenshots under a timestamped output directory.
- Write `summary.xlsx` with status, screenshot paths, failure reason, and timing.
- Continue processing later stocks if one stock fails.
- Support a first-run calibration step for UI positions and navigation paths.

Out of scope for the first version:

- Automated trading, order entry, order cancellation, or transaction confirmation.
- Reading or storing brokerage credentials.
- Scraping hidden/private Tonghuashun APIs.
- Real-time monitoring or scheduled background execution.
- Automatically generating Word or PDF reports.

## User Workflow

1. The user prepares an Excel or CSV file with at least `code`.
2. The user starts the runner and points it at the input file.
3. On first use, the runner asks the user to calibrate the Tonghuashun window,
   search box, page navigation, and screenshot area.
4. The runner creates `outputs/YYYY-MM-DD_HHMM/`.
5. For each stock, the runner searches the code, navigates through the research
   pages, captures screenshots, and records results.
6. At the end, the user opens `summary.xlsx` to review which stocks succeeded,
   which failed, and where each screenshot was saved.

## Output Layout

```text
outputs/YYYY-MM-DD_HHMM/
  summary.xlsx
  600519_贵州茅台/
    01_home.png
    02_kline.png
    03_f10.png
    04_finance.png
```

If `name` is missing, the stock folder should use the code only.

## Summary Workbook

`summary.xlsx` should contain one row per stock with these columns:

- `code`
- `name`
- `note`
- `status`: `success`, `partial`, or `failed`
- `home_screenshot`
- `kline_screenshot`
- `f10_screenshot`
- `finance_screenshot`
- `failure_reason`
- `started_at`
- `finished_at`

A stock is `success` only when all four screenshots are captured. It is
`partial` when at least one screenshot is captured but not all pages succeed. It
is `failed` when no screenshot is captured.

## Architecture

### CLI Runner

The CLI runner owns argument parsing, path setup, input loading, batch iteration,
and summary writing. It should expose a simple command such as:

```bash
python -m ths_research_runner run --input stocks.xlsx
```

The runner should also support a calibration command:

```bash
python -m ths_research_runner calibrate
```

### Input Loader

The input loader reads `.xlsx` and `.csv` files into a normalized list of stock
records. It validates that `code` exists, preserves `name` and `note` if present,
and reports invalid rows before UI automation begins.

### Tonghuashun Controller

The controller owns all desktop interaction. It launches or focuses
Tonghuashun, searches stock codes, navigates pages, and captures screenshots.
On macOS, the first implementation should use AppleScript and Accessibility
automation where reliable. Image-based location can be added for controls that
do not expose stable accessibility metadata.

The controller must centralize the safety checks that prevent trading-related
automation.

### Calibration Store

Calibration data should be stored locally in a small config file, such as
`.ths_research_runner/config.json`. The config may contain window geometry,
search box coordinates, navigation coordinates, and screenshot region. It must
not contain account credentials.

### Artifact Writer

The artifact writer creates stock folders, writes screenshots with stable names,
and exposes the paths used by the summary writer.

## Safety Rules

- The controller must not click controls whose visible label or configured
  target is related to buy, sell, cancel, submit, confirm, order, or trade.
- The calibration flow must not ask the user to identify trading buttons.
- The runner must stop if Tonghuashun is displaying a modal or page that appears
  related to order entry or transaction confirmation.
- The tool must not store credentials, session cookies, account identifiers, or
  broker-specific secrets.
- Any future trading-related feature requires a separate design review and
  explicit approval.

## Error Handling

- Invalid input file: fail before opening Tonghuashun and print the validation
  errors.
- Missing Tonghuashun app: fail with a clear message naming the expected path.
- Stock search failure: mark the stock `failed` and continue.
- Page navigation failure: mark the stock `partial` if any previous screenshot
  exists, otherwise `failed`.
- Screenshot failure: retry once, then record the failure and continue.
- Unexpected trading/order modal: stop the current run and write the summary for
  completed stocks.

## Testing

Unit tests should cover:

- Excel and CSV input parsing.
- Required and optional column handling.
- Output directory and screenshot path generation.
- Summary status calculation.
- Safety keyword detection for forbidden UI targets.

Manual verification should cover:

- Launching or focusing `/Applications/同花顺.app`.
- Searching one known stock code.
- Capturing the four configured pages.
- Running a small batch of two or three stocks.
- Confirming the runner does not interact with trading pages or buttons.

## Open Implementation Notes

- The exact Tonghuashun navigation coordinates and accessibility identifiers
  will be discovered during calibration and first implementation.
- If AppleScript cannot reliably access a control, use image matching only for
  non-trading research controls.
- The first implementation should favor reliability and visible audit trails over
  speed.

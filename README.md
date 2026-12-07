# LogPulse – Day 1 (Bosch BGSW AI hackathon)

Turns historical infrastructure logs (BGL, BlueGene/L supercomputer, from Loghub) into early warnings.
Day 1 answers: how we explored the logs, what patterns we found, and which early signals indicate risk.

## Setup (Windows, Python 3.12)

```powershell
python -m pip install -r requirements.txt
```

If `import drain3` fails after installing (the drain3 0.9.11 sdist can build an empty wheel with new
setuptools), rebuild it with an older setuptools:

```powershell
Set-Content -Encoding ascii constraints.txt "setuptools<70"
$env:PIP_CONSTRAINT = "$PWD\constraints.txt"
python -m pip install --no-cache-dir --force-reinstall --no-deps drain3==0.9.11
$env:PIP_CONSTRAINT = $null
```

## Data

```powershell
mkdir data\raw
curl.exe -L -o data\raw\BGL.zip "https://zenodo.org/records/8196385/files/BGL.zip?download=1"
tar -xf data\raw\BGL.zip -C data\raw
```

The log is `data/raw/BGL.log` (4,747,963 lines, about 709 MB). `data/raw/`, `*.zip` and `*.log` are git-ignored.

## Run

```powershell
python run_day1.py                    # first 500,000 lines (default)
python run_day1.py --max-lines 200000 # any line limit
python run_day1.py --full             # whole file
python run_day1.py --z-threshold 4.0  # change the robust z-score threshold (default 3.5)
streamlit run app.py                  # dashboard at http://localhost:8501
```

Each run prints "NUMBERS FOR THE JUDGES" blocks and overwrites `outputs/`. The committed `outputs/` come from
`python run_day1.py --full` (4,747,963 lines, about 75 s on a laptop; the 500,000-line default takes about 7 s).

Dashboard tabs: Exploration (EDA numbers and charts), Anomalies (verdicts, check results, evidence lines),
Early Signals, Evaluation (metrics, before/after Skeptic), Agents (flow diagram, status/runtime, summary),
Log Explorer (filter by time, component, level, node prefix, message text).

## How it works

`run_day1.py` runs a LangGraph flow (`src/graph.py`):

`START → Sentinel → Pathologist → router → findings (detailed | review | normal) → END`

The shared state holds summaries and file paths only, never raw log lines. Each node records its status and runtime;
a failing node records its error and the flow still reaches findings.

- **Sentinel** (`src/sentinel.py`): regex parse into evidence_id (`L-<line number>`), timestamp, node, component,
  level, message, label. Lines that fail go to `quarantine.parquet`. Drain3 templates with Drain3's default masking
  (numbers, hex, IPs, IDs). 5-minute system-wide windows (empty windows kept as zeros): total lines, error-like lines
  (FATAL/ERROR/SEVERE/FAILURE), error rate, unique templates, never-seen-before templates. EDA charts.
- **Pathologist** (`src/pathologist.py`):
  - Robust z-score of error-like lines vs the median/MAD of the previous 288 windows (past only, 12-window warm-up,
    robust scale never below 1 line).
  - Isolation Forest on the window features, trained on training windows only (`random_state=42`), threshold = 99th
    percentile of training scores.
  - Skeptic checks per candidate: (a) both detectors agree, (b) flagged for 2+ consecutive windows ending at this one,
    (c) error rate rose to at least max(1.5 × 24 h baseline, baseline + 5 points), (d) error-like lines present.
    CONFIRM if (a), or (b) and (c). WATCH if at least one check passes (the brief said "exactly one"; we use "at least
    one" so that more passing checks never give a weaker verdict). REJECT otherwise. Windows with FATAL lines are never
    rejected.
  - Early signals (training only): alert episodes (new episode after 60 min without alerts); template rate among
    normal lines in the 60 min before each episode vs the rest of training.
  - Evaluation (test only): a window is abnormal if it contains any alert line.
- Labels are used only for evaluation and early-signal discovery, never as detector features.
- Time split: first 60% of the time range is training, the last 40% is test. All thresholds/models fit on training.

## Outputs (`outputs/`)

| File | Content |
|---|---|
| `structured_logs.parquet` | parsed lines (git-ignored, large) |
| `quarantine.parquet` | lines that failed to parse |
| `template_catalog.parquet` | template_id, template, count, first_seen, last_seen |
| `windows.parquet` | 5-minute window features |
| `windows_scored.parquet` | windows + detector scores and verdicts (git-ignored) |
| `eda.json`, `chart_*.html` | EDA numbers and Plotly charts |
| `anomalies.parquet` | every candidate window: verdict, check results, evidence IDs and lines (read by Day 2 agents) |
| `early_signals.parquet` | top 10 pre-episode templates with counts and example lines |
| `evaluation.json` | window- and episode-level metrics |
| `findings.json`, `summary.md` | Log Analysis Agent report |

Every JSON output has `run`/`lines_read`, and every parquet file stores `lines_read` in its metadata.

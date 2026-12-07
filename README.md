# LogPulse, Day 1 (Bosch BGSW AI hackathon)

LogPulse turns historical infrastructure logs into early warnings. We use BGL, the BlueGene/L supercomputer log from Loghub. Day 1 covers how we explored the logs, the patterns we found, and which signals show up before trouble.

## Setup

Windows, Python 3.12:

```powershell
python -m pip install -r requirements.txt
```

On our machine the drain3 0.9.11 package built an empty wheel with a recent setuptools, so `import drain3` failed. Rebuilding it against an older setuptools fixed it:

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

The log ends up at `data/raw/BGL.log` (4,747,963 lines, about 709 MB). Git ignores `data/raw/`, `*.zip` and `*.log`.

## Run

```powershell
python run_day1.py                    # first 500,000 lines (default)
python run_day1.py --max-lines 200000 # any line limit
python run_day1.py --full             # whole file
python run_day1.py --z-threshold 4.0  # change the robust z-score threshold (default 3.5)
streamlit run app.py                  # dashboard at http://localhost:8501
```

Each run prints "NUMBERS FOR THE JUDGES" blocks and overwrites `outputs/`. The committed `outputs/` come from `python run_day1.py --full`, which takes about 75 s on a laptop. The 500,000-line default takes about 7 s.

The dashboard has six tabs. Exploration shows the EDA numbers and charts. Anomalies lists every flagged window with its verdict, the four check results and the evidence lines. Early Signals and Evaluation hold the signal tables, the metrics and a before/after comparison for the Skeptic. Agents draws the flow with each agent's status and runtime next to the summary, and Log Explorer filters the parsed lines by time, component, level, node prefix and message text.

## How it works

`run_day1.py` runs a LangGraph flow defined in `src/graph.py`:

`START → Sentinel → Pathologist → router → findings (detailed | review | normal) → END`

The shared state only carries summaries and file paths, never raw log lines. Each node records its status and runtime. If a node fails, the error is stored and the flow still reaches findings.

Sentinel (`src/sentinel.py`) parses each line with a regex into evidence_id (`L-<line number>`), timestamp, node, component, level, message and label. Lines that don't parse go to `quarantine.parquet`, and lines that are only missing the type field are repaired and counted. Drain3 mines templates with its default masking for numbers, hex values, IPs and IDs. The lines are then counted in system-wide 5-minute windows, with empty windows kept as zeros: total lines, error-like lines (FATAL/ERROR/SEVERE/FAILURE), error rate, unique templates and templates never seen before. Sentinel also writes the EDA charts.

Pathologist (`src/pathologist.py`) runs two detectors on the windows:

- A robust z-score of error-like lines against the median and MAD of the previous 288 windows (24 h, past only), with a 12-window warm-up and a scale that never drops below 1 line.
- An Isolation Forest on the window features, trained on training windows only (`random_state=42`). Its threshold is the 99th percentile of the training scores.

Every flagged window then goes through four Skeptic checks: (a) both detectors agree, (b) it is the second or later flagged window in a row, (c) the error rate reached at least max(1.5 × the 24 h baseline, baseline + 5 points), and (d) it has error-like lines. A window is CONFIRM if (a) passes, or if (b) and (c) both pass. It is WATCH if at least one check passes. The brief said "exactly one", but that would let a window with more passing checks get a weaker verdict. Anything else is REJECT, except that a window with FATAL lines is never rejected.

Early signals come from the training period only. Alert lines are grouped into episodes (a new one starts after 60 minutes without alerts), and each template's rate among normal lines in the 60 minutes before an episode is compared with its rate in the rest of training. Evaluation uses the test period only, and a window counts as abnormal if it contains any alert line.

Labels are used for evaluation and for finding early signals, never as detector features. The first 60% of the time range is training and the last 40% is test, and every threshold and model is fitted on training.

## Outputs (`outputs/`)

| File | Content |
|---|---|
| `structured_logs.parquet` | parsed lines (git-ignored, large) |
| `quarantine.parquet` | lines that failed to parse |
| `template_catalog.parquet` | template_id, template, count, first_seen, last_seen |
| `windows.parquet` | 5-minute window features |
| `windows_scored.parquet` | windows with detector scores and verdicts (git-ignored) |
| `eda.json`, `chart_*.html` | EDA numbers and Plotly charts |
| `anomalies.parquet` | every candidate window: verdict, check results, evidence IDs and lines (read by the Day 2 agents) |
| `early_signals.parquet` | two top-10 lists of templates seen before episodes (by ratio and by number of episodes), with counts and example lines |
| `evaluation.json` | window-level and episode-level metrics |
| `findings.json`, `summary.md` | Log Analysis Agent report |

Every JSON output records `run` and `lines_read`, and every parquet file stores `lines_read` in its metadata.

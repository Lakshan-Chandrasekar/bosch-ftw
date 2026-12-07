# LogPulse

LogPulse is our Day 1 project for the Bosch AI Innovation Hackathon. It reads the log of the Blue Gene/L supercomputer (the BGL dataset), finds unusual 5-minute periods, double-checks each one before raising it, and shows the real log lines behind every alert. It also looks for messages that tend to appear in the hour before trouble starts.

No LLM is used. Everything is plain Python: regex parsing, Drain3 templates, a robust z-score, an Isolation Forest, and a LangGraph flow that ties the steps together.

## How it works

`run_day1.py` runs this LangGraph flow:

`START → Sentinel → Pathologist → router → findings → END`

The Sentinel agent (`src/sentinel.py`) parses every line into evidence ID, timestamp, node, component, level, message and label. The evidence ID is the line number, for example `L-00000125`. Lines that cannot be parsed go to a quarantine file and are counted, never dropped. Lines that are only missing the type field are repaired and counted. Drain3 groups the messages into templates, and the lines are counted in 5-minute windows (total lines, error-like lines, error rate, unique templates, new templates). Empty windows are kept as zeros.

The Pathologist agent (`src/pathologist.py`) runs two detectors on the windows. The first is a robust z-score of error-like lines against the median of the previous 24 hours. The second is an Isolation Forest trained on the training windows only. Every window that either detector flags goes to the Skeptic, which runs four checks and stores the measured value, threshold, PASS/FAIL and a one-line reason for each:

- (a) both detectors agree
- (b) the window is the second or later flagged window in a row
- (c) the error rate went up, not just the number of lines
- (d) there are error-like lines (FATAL, ERROR, SEVERE or FAILURE)

The verdict is CONFIRM if (a) passes, or if (b) and (c) both pass. It is WATCH if at least one check passes, and REJECT if none do. A window with FATAL lines is never rejected. (The brief said WATCH means "exactly one check passes". We use "at least one" so that passing more checks can never give a weaker verdict.) Every CONFIRM and WATCH comes with three real log lines and their evidence IDs.

The Pathologist also finds early signals and grades the results. The router then picks a detailed, review or normal report depending on the verdicts, and the findings step writes `findings.json` and a plain-English `summary.md`. Every agent records its status and runtime. If one fails, the error is saved and the flow still writes the report.

Labels are used only to grade the results and to look for early signals in the training period. The detectors never see them. The first 60% of the time range is training and the last 40% is test, and every threshold and model is set on training data only.

## Dataset

BGL comes from Loghub. Each line starts with a label: `-` means a normal line, anything else is an alert category set by experts.

```powershell
mkdir data\raw
curl.exe -L -o data\raw\BGL.zip "https://zenodo.org/records/8196385/files/BGL.zip?download=1"
tar -xf data\raw\BGL.zip -C data\raw
```

This gives `data/raw/BGL.log`: 4,747,963 lines, about 743 MB. It is in `.gitignore` and is never committed.

## Install

Python 3.12 on Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\activate
$env:PIP_CONSTRAINT = "$PWD\build-constraints.txt"
python -m pip install -r requirements.txt
$env:PIP_CONSTRAINT = $null
```

drain3 0.9.11 is only published as source code, and with a recent setuptools it builds an empty package. `build-constraints.txt` makes pip build it with an older setuptools. If `import drain3` still fails, pip may be reusing a broken copy from its cache: run `python -m pip cache remove drain3`, then the install again.

## Run

```powershell
python run_day1.py                    # first 500,000 lines (default, a few seconds)
python run_day1.py --full             # whole file (about a minute on our laptop)
python run_day1.py --max-lines 200000 # any line limit
python run_day1.py --z-threshold 4.0  # change the z-score threshold (default 3.5)
streamlit run app.py                  # dashboard at http://localhost:8501
```

Each run prints its numbers and overwrites `outputs/`. The `outputs/` folder in this repo comes from `python run_day1.py --full`.

The dashboard has six tabs: Exploration (data overview and charts), Anomalies (every flagged window with its checks and evidence lines), Early Signals, Evaluation (scores, and results before and after the Skeptic), Agents (the flow, each agent's status and runtime, and the summary), and Log Explorer (filter lines by time, component, level, node and text).

## Files

| File | What it does |
|---|---|
| `run_day1.py` | command line entry point; runs the flow and prints the numbers |
| `src/sentinel.py` | parsing, quarantine, Drain3 templates, 5-minute windows, data overview and charts |
| `src/pathologist.py` | z-score, Isolation Forest, Skeptic checks, evidence, early signals, evaluation |
| `src/graph.py` | LangGraph flow, router and the written report |
| `app.py` | Streamlit dashboard |
| `requirements.txt` | pinned package versions |
| `build-constraints.txt` | makes pip build drain3 correctly (see Install) |

## Outputs

| File | What it holds |
|---|---|
| `structured_logs.parquet` | every parsed line (not committed, about 100 MB) |
| `quarantine.parquet` | lines that could not be parsed, with the reason |
| `template_catalog.parquet` | every Drain3 template with its count and first and last time seen |
| `windows.parquet` | the 5-minute window features |
| `windows_scored.parquet` | windows with detector scores and verdicts (not committed) |
| `eda.json`, `chart_*.html` | data overview numbers and charts |
| `anomalies.parquet` | every flagged window: verdict, the four checks, evidence IDs and lines, top nodes and templates |
| `early_signals.parquet` | templates seen more often before alert episodes, ranked by ratio and by how many episodes they precede |
| `evaluation.json` | scores on the test period |
| `findings.json`, `summary.md` | the final report |

Every JSON file records how many lines were read, and every parquet file stores it in its metadata.

## Results on the full file

From `outputs/eda.json` and `outputs/evaluation.json`:

- 4,747,963 lines read: 4,747,953 parsed, 10 quarantined, 306 repaired. 214.68 days, 69,252 nodes, 808 templates.
- 507,103 of the 855,501 FATAL lines are labelled normal, so a FATAL level on its own does not mean an alert.
- The test period is 85.87 days. 317 of its 24,731 windows contain alert lines.

| Method (test period) | Precision | Recall | F1 | False alarms per day |
|---|---|---|---|---|
| z-score alone | 0.526 | 0.83 | 0.644 | 2.76 |
| Isolation Forest alone | 0.734 | 0.435 | 0.547 | 0.58 |
| Either detector, before the Skeptic | 0.51 | 0.83 | 0.631 | 2.95 |
| Skeptic CONFIRM | 0.664 | 0.524 | 0.586 | 0.98 |

There are 189 alert episodes in the test period. 17 of them (9.0%) had a CONFIRM or WATCH alarm in the hour before they started, while a random moment has a 14.7% chance of such an alarm. 165 of the 189 had an alarm during the episode. More detail is in `outputs/summary.md`.

## Limitations

- BGL has no CPU, memory, response times, service names or request IDs. We only have log text, levels, components and node locations, so components and racks/nodes stand in for services.
- The thresholds (z-score 3.5, 99th percentile, 60-minute episode gap, the 1.5x error-rate rule, 5-minute windows) are starting values. We have not tuned or validated them.
- Labels are only used for grading and for finding early signals in training.
- Alerts come in bursts, so for early warning we group them into episodes and only score the start of each episode.
- The alarms are not early warnings yet: 9.0% before an episode against 14.7% by chance. They are good at catching a problem while it happens.
- The Skeptic cuts false alarms from 2.95 to 0.98 per day, but recall drops from 0.83 to 0.524.
- Detection is system-wide. It does not yet say which rack or node is failing.

## Day 2 plan

- Correlation: count windows per rack and midplane and check how failures spread between nodes.
- Prediction: use the early-signal templates from the last hour as features and see whether they beat the 14.7% chance level.
- Advisor: an agent that turns each CONFIRM into a suggested next step, based on its evidence lines.
- LangGraph: add these as new nodes after the Pathologist in the existing flow.
- Dashboard: add tabs for correlation, prediction and the advisor.

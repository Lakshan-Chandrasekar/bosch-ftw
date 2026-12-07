# Overnight log

(Summary goes here at the end.)

## Decisions and notes (one line of reasoning each)

### Setup
- Real Day 1 code was in the OneDrive copy; D drive had 0 byte placeholders. Copied the code into the empty files only, nothing overwritten.
- `origin` now points to Lakshan-Chandrasekar/bosch-ftw, old remote kept as `old-bsgwin`. Pushed once (Stage A) on request. No pushes overnight.
- Commit messages shortened before the first push; old history kept on local branch `backup/before-reword`.
- Added `.gitattributes` marking PDFs binary, because git's CRLF conversion would corrupt them.
- Test mode via env var `LOGPULSE_TEST_LINES=100000` instead of editing `max_lines` in config: outputs go to `data/processed_test/`, so a test run can never overwrite the full results.

### Stage A
- Doctor baseline = previous 288 ACTIVE windows: 77% of windows are silent, so a 24 h baseline was 0 and any burst looked huge (12,279 of 14,494 active windows had a zero baseline).
- Removed volume and entropy from the z score: only 18% and 12% of windows they flagged had a real alert; the Isolation Forest still sees all ten features.
- Isolation Forest fit on active windows, contamination 0.10 of active windows (about 1,450, close to the old 1,237).
- Skeptic: single window passes persistence with 10+ severe lines (63% of incidents are one 5 minute window). Picked 10 without tuning: 75% of active windows have 0 severe lines.
- Skeptic noise rule never rejects a window with severe lines: it was hiding 54 FATAL alert lines inside 4,000 routine lines.
- Kept the two huge merged events (352 and 301 templates): every member is a memory dump or float register dump line.
- TOO GOOD TO BE TRUE CHECK: every BGL alert line is FATAL (348,398) or FAILURE (62). Our severity features partly measure the labels themselves. Stated openly in README and reports.

### Day 2
- Incidents: 525 total; train 337 (to 2005-10-10 18:40), validation 99 (to 2005-11-22 17:20), test 89 (to 2006-01-04 16:00).
- DISTRIBUTION SHIFT: train incidents are 76% kernel, test incidents are 73% application / job. The Forecaster learns mostly kernel incidents and is tested mostly on application ones. Reported per category.
- Day 1 on the TEST range only (the untouched number): confirmed + downgraded precision 0.664, incident recall 0.865; confirmed only precision 0.731, recall 0.753.
- Data formats for all Day 2 files fixed up front in `docs/DATA_CONTRACTS.md` so parallel agents code against the same shapes.

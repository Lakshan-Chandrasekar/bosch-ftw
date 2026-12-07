# LogPulse Day 1 summary (first 500,000 lines)

## Dataset explored

BGL (BlueGene/L supercomputer logs, Loghub), first 500,000 lines: 500,000 lines parsed, 0 quarantined. Time span 2005-06-03 15:42 to 2005-06-14 09:53 (10.76 days), 33,312 distinct nodes. The first 60% of the time range (until 2005-06-10 02:37) is training, the last 40% is test.

## Key patterns

- Severity is skewed: FATAL 266,729 lines vs INFO 233,147. 59,882 of 266,729 FATAL lines are labelled normal, so a FATAL level alone does not mean an alert.
- Alerts: 206,847 alert lines vs 293,153 normal; categories KERNDTLB 152,659, KERNSTOR 50,864, APPREAD 3,181, KERNRTSP 133, KERNMC 10.
- Bursty traffic: 2,491 of 3,099 five-minute windows are empty.
- Drain3 reduces 500,000 lines to 159 templates (3144.7 lines per template). Most frequent: `generating core.<NUM>` (189,334); `data TLB error interrupt` (152,659); `data storage interrupt` (50,864).
- Nodes with most FATAL/ERROR/SEVERE/FAILURE lines: R30-M0-N9-C:J16-U01 (152,229), R33-M1-ND-C:J15-U11 (123), R22-M0-N7-C:J09-U01 (114), R22-M0-N7-C:J04-U01 (114), R22-M0-N7-C:J08-U01 (76).

## Top confirmed anomalies

The detectors flagged 155 windows; the Skeptic returned CONFIRM 116, WATCH 39, REJECT 0. Back-to-back windows are grouped into incidents and the strongest window of each is shown.

**1. 2005-06-14 09:50:00 to 2005-06-14 09:55:00** (test, incident 2005-06-14 09:30:00 to 2005-06-14 09:55:00 (5 windows)): 10,412 error-like lines vs a 24 h baseline median of 0.0; z = 10412.0, Isolation Forest score 0.819. Top nodes: R20-M1-N6-C:J02-U01 (2), R20-M1-N6-C:J02-U11 (2), R20-M1-N6-C:J03-U01 (2).

Checks: a) PASS: both detectors flagged this window; b) PASS: 5 consecutive flagged window(s) up to and including this one; c) FAIL: error rate 100.0% vs 24h baseline 86.1% (volume, not rate); d) PASS: 10412 error-like lines, 10412 FATAL

```
L-00489589  KERNSTOR 1118767800 2005.06.14 R12-M0-NF-C:J04-U11 2005-06-14-09.50.00.015300 R12-M0-NF-C:J04-U11 RAS KERNEL FATAL data storage interrupt
L-00499667  - 1118767996 2005.06.14 R25-M0-N3-C:J09-U11 2005-06-14-09.53.16.412228 R25-M0-N3-C:J09-U11 RAS KERNEL FATAL instruction address: 0x00004ed8
L-00489590  KERNSTOR 1118767800 2005.06.14 R12-M0-NF-C:J02-U01 2005-06-14-09.50.00.042056 R12-M0-NF-C:J02-U01 RAS KERNEL FATAL data storage interrupt
```

**2. 2005-06-13 17:45:00 to 2005-06-13 17:50:00** (test, incident 2005-06-13 17:35:00 to 2005-06-13 17:55:00 (4 windows)): 9,650 error-like lines vs a 24 h baseline median of 0.0; z = 9650.0, Isolation Forest score 0.818. Top nodes: R00-M0-N1-C:J02-U01 (1), R00-M0-N1-C:J02-U11 (1), R00-M0-N1-C:J03-U01 (1).

Checks: a) PASS: both detectors flagged this window; b) PASS: 3 consecutive flagged window(s) up to and including this one; c) FAIL: error rate 100.0% vs 24h baseline 74.0% (volume, not rate); d) PASS: 9650 error-like lines, 9650 FATAL

```
L-00399354  - 1118709900 2005.06.13 R10-M0-N5-C:J05-U11 2005-06-13-17.45.00.033721 R10-M0-N5-C:J05-U11 RAS KERNEL FATAL instruction address: 0x00004ed8
L-00399355  - 1118709900 2005.06.13 R10-M0-N5-C:J03-U11 2005-06-13-17.45.00.060678 R10-M0-N5-C:J03-U11 RAS KERNEL FATAL instruction address: 0x00004ed8
L-00399356  - 1118709900 2005.06.13 R10-M0-N5-C:J07-U11 2005-06-13-17.45.00.087972 R10-M0-N5-C:J07-U11 RAS KERNEL FATAL instruction address: 0x00004ed8
```

**3. 2005-06-14 09:15:00 to 2005-06-14 09:20:00** (test, incident 2005-06-14 09:05:00 to 2005-06-14 09:25:00 (4 windows)): 9,432 error-like lines vs a 24 h baseline median of 0.0; z = 9432.0, Isolation Forest score 0.818. Top nodes: R00-M0-N1-C:J02-U01 (1), R00-M0-N1-C:J02-U11 (1), R00-M0-N1-C:J03-U01 (1).

Checks: a) PASS: both detectors flagged this window; b) PASS: 3 consecutive flagged window(s) up to and including this one; c) FAIL: error rate 100.0% vs 24h baseline 77.1% (volume, not rate); d) PASS: 9432 error-like lines, 9432 FATAL

```
L-00446184  - 1118765700 2005.06.14 R16-M1-N6-C:J04-U11 2005-06-14-09.15.00.012475 R16-M1-N6-C:J04-U11 RAS KERNEL FATAL instruction address: 0x00004ed8
L-00446185  - 1118765700 2005.06.14 R16-M1-N6-C:J02-U01 2005-06-14-09.15.00.040103 R16-M1-N6-C:J02-U01 RAS KERNEL FATAL instruction address: 0x00004ed8
L-00446186  - 1118765700 2005.06.14 R16-M1-N6-C:J02-U11 2005-06-14-09.15.00.068083 R16-M1-N6-C:J02-U11 RAS KERNEL FATAL instruction address: 0x00004ed8
```

**4. 2005-06-11 17:50:00 to 2005-06-11 17:55:00** (test, incident 2005-06-11 17:15:00 to 2005-06-11 23:40:00 (77 windows)): 2,133 error-like lines vs a 24 h baseline median of 0.0; z = 2133.0, Isolation Forest score 0.78. Top nodes: R30-M0-N9-C:J16-U01 (2133).

Checks: a) PASS: both detectors flagged this window; b) PASS: 8 consecutive flagged window(s) up to and including this one; c) FAIL: error rate 100.0% vs 24h baseline 99.3% (volume, not rate); d) PASS: 2133 error-like lines, 2133 FATAL

```
L-00236089  KERNDTLB 1118537400 2005.06.11 R30-M0-N9-C:J16-U01 2005-06-11-17.50.00.035779 R30-M0-N9-C:J16-U01 RAS KERNEL FATAL data TLB error interrupt
L-00236090  KERNDTLB 1118537400 2005.06.11 R30-M0-N9-C:J16-U01 2005-06-11-17.50.00.212396 R30-M0-N9-C:J16-U01 RAS KERNEL FATAL data TLB error interrupt
L-00236091  KERNDTLB 1118537400 2005.06.11 R30-M0-N9-C:J16-U01 2005-06-11-17.50.00.322486 R30-M0-N9-C:J16-U01 RAS KERNEL FATAL data TLB error interrupt
```

**5. 2005-06-05 08:10:00 to 2005-06-05 08:15:00** (train, incident 2005-06-05 08:05:00 to 2005-06-05 08:15:00 (2 windows)): 2,045 error-like lines vs a 24 h baseline median of 0.0; z = 2045.0, Isolation Forest score 0.826. Top nodes: R32-M0-N0-C:J02-U01 (38), R32-M0-N0-C:J09-U01 (38), R32-M0-NC-C:J05-U01 (38).

Checks: a) PASS: both detectors flagged this window; b) PASS: 2 consecutive flagged window(s) up to and including this one; c) PASS: error rate 73.7% vs 24h baseline 3.6% (rose); d) PASS: 2045 error-like lines, 2045 FATAL

```
L-00072535  KERNDTLB 1117984200 2005.06.05 R37-M0-N8-C:J11-U01 2005-06-05-08.10.00.787985 R37-M0-N8-C:J11-U01 RAS KERNEL FATAL data TLB error interrupt
L-00073247  - 1117984220 2005.06.05 R36-M0-N2-C:J15-U01 2005-06-05-08.10.20.307642 R36-M0-N2-C:J15-U01 RAS KERNEL FATAL instruction address: 0x0000df30
L-00073302  - 1117984221 2005.06.05 R36-M0-N2-C:J15-U01 2005-06-05-08.10.21.765689 R36-M0-N2-C:J15-U01 RAS KERNEL FATAL data address: 0x7c1b0040
```

## Early signals (training period only)

16 alert episodes in training. For each template we compare how often it appears in normal lines during the 60 minutes before an episode vs the rest of training.

| Template | Ratio | Before | Elsewhere | Episodes preceded |
|---|---|---|---|---|
| `<NUM> torus receiver <*> input pipe error(s) (dcr <HEX>) detected and corrected` | x101.2 | 338 | 28 | 5/16 |
| `<NUM> tree receiver <NUM> in re-synch state event(s) (dcr <HEX>) detected` | x13.4 | 40 | 25 | 7/16 |
| `ciod: Error loading <*> invalid or missing program image, No such file or direct` | x9.2 | 128 | 120 | 1/16 |
| `CE sym <NUM>, at <HEX>, mask <HEX>` | x5.8 | 2,743 | 4,083 | 12/16 |
| `ciod: pollControlDescriptors: Detected the debugger died.` | x4.4 | 38 | 74 | 3/16 |

## How well it works (test period)

Test period: 4.3 days, 91 of 1,239 windows (7.3%) contain alert lines.

| Detector | Precision | Recall | F1 | False alarms/day |
|---|---|---|---|---|
| z-score alone | 0.874 | 0.989 | 0.928 | 3.02 |
| Isolation Forest alone | 0.935 | 0.956 | 0.946 | 1.39 |
| either detector (before Skeptic) | 0.874 | 0.989 | 0.928 | 3.02 |
| Skeptic CONFIRM | 0.917 | 0.967 | 0.941 | 1.86 |
| Skeptic CONFIRM or WATCH | 0.874 | 0.989 | 0.928 | 3.02 |

The Skeptic changes false alarms per day from 3.02 to 1.86 and recall from 0.989 to 0.967.
Early warning: 3 of 7 test episodes had a CONFIRM or WATCH alarm in the 60 minutes before they started (median lead 26.3 min). At a random time the chance of such an alarm is 15.5%. With only 7 episodes this is weak evidence.

## What to investigate on Day 2

- Correlation across nodes: CONFIRM windows name 63 distinct nodes in their top-3 lists; most frequent R30-M0-N9-C:J16-U01 (78), R00-M0-N0-I:J18-U01 (7), R00-M0-N0-I:J18-U11 (7), R00-M0-N4-I:J18-U01 (7), R00-M0-N1-C:J02-U01 (4). Check whether failures spread within a rack/midplane (R..-M..) and in what order.
- Prediction: use counts of the early-signal templates in the trailing hour as features (the strongest, `<NUM> torus receiver <*> input pipe error(s) (dcr <HEX>) det`, is x101.2 more frequent before episodes) and test whether they raise the pre-episode hit rate above chance.
- Re-run on the full file (`python run_day1.py --full`) to get many more test episodes.

## Agent run

- **sentinel**: ok in 4.91 s
- **pathologist**: ok in 1.44 s
- **router**: ok in 0.0 s
- **findings_detailed**: ok in 0.03 s

# Presentation outline (draft, 5 minute talk)

Seven slides, about 3 minutes 20 seconds of slides, then about 90 seconds of live Time Machine demo (the end of `demo_script.md`).
Numbers in `<!-- ... -->` comments are filled in after the final Day 2 run. Keep each slide to a title, one picture or table, and at most three short lines.

## Slide 1: On call engineers drown in alerts (0:00 to 0:30)

On the slide:
- BGL supercomputer log: 4,747,963 lines, 214 days, 348,460 alert lines.
- One screenshot of raw log lines, too small to read on purpose.

Speaker notes:
- This is one machine's log for seven months. Nobody reads it.
- Most alerting fires when something is already broken, and much of it is noise, so people stop trusting it.
- We wanted three things: less noise, a warning before the incident, and a clear next step.

## Slide 2: What LogPulse does (0:30 to 1:10)

On the slide:
- The architecture diagram from the README (Day 1 and Day 2 boxes), with each agent tagged: statistics, rules, ML or LLM.

Speaker notes:
- Reader, Doctor and Skeptic turn lines into a short list of checked anomalies. That is regex, Drain3, an embedding model, a robust z score, an Isolation Forest and four rules.
- Detective, Forecaster and Recommender explain, warn and suggest. Statistics, a graph, one supervised model and a hand written playbook.
- The Advisor is the only LLM, and it is optional. LangGraph runs everything in order.

## Slide 3: Three numbers (1:10 to 1:40)

On the slide (three big numbers, one line each):
- <!-- HEADLINE_LEAD_TIME --> **TBD** minutes median warning before a new incident starts (TEST range, 3 warnings a day)
- <!-- HEADLINE_ALERT_REDUCTION --> **TBD** raw lines -> **TBD** confirmed anomalies
- <!-- HEADLINE_FALSE_ALARMS --> **TBD** -> **TBD** false alarms a day, before vs after the Skeptic

Speaker notes:
- All three are measured on the TEST range, the last 20% of the time range. The Forecaster never trained or tuned on it.
- The lead time is the one we care about most. It is the time an engineer gets to act.
<!-- Keep all three numbers on the TEST range so this note stays true. -->

- <!-- Optional: one sentence comparing with the best simple baseline from forecast_eval.json -->

## Slide 4: How we kept it honest (1:40 to 2:10)

On the slide:
- Strict time split: TRAIN 60% / validation 20% / TEST 20%, never random.
- Labels only grade. The one exception: the Forecaster and precursor mining learn from TRAIN labels only.
- Every answer cites evidence IDs (INC-, ANOM-, PRED-, REC-).

Speaker notes:
- A random split would leak the future into training, so we split by time.
- Forecast thresholds and probability calibration use the validation range. The TEST range is used once, for the final numbers. (Day 1 settings were picked on the whole log; the README says so.)
- If the Advisor says something, you can look up every ID it cites in the dashboard and see the evidence behind it.

## Slide 5: What does not work yet (2:10 to 2:45)

On the slide:
- Every BGL alert line is FATAL or FAILURE, so severity partly measures the labels. Catching an incident while it happens is easy here. Warning before onset is the real test.
- TRAIN incidents are 76% kernel, TEST incidents 73% application / job.
- The playbook is ours, not the BGL operators'. The root cause is a candidate.

Speaker notes:
- We found the severity overlap ourselves, and it changed what we measure: lead time before onset, not detection during the incident.
- The distribution shift makes the TEST numbers harder, and we report them per category.
- With 89 TEST incidents every number has a wide margin of error.

## Slide 6: Why this fits Bosch (2:45 to 3:20)

On the slide:
- Runs on one laptop or in Docker. Local LLM through Ollama, cloud LLM only if you add a key.
- An alert budget: the team picks how many warnings a day it accepts.
- New log source = one new adapter file (`src/adapters/`).

Speaker notes:
- Plant, test bench and vehicle logs often cannot leave the site, so local by default matters.
- The budget turns the model into a decision the on call team owns, instead of a threshold we picked.
- Rack and midplane are just two levels of "where". In a plant that could be line and station.

## Slide 7: Time Machine, live (3:20 to 5:00)

On the slide:
- Only the title "Would we have seen it coming?" Switch to the dashboard.

Speaker notes:
- Pick <!-- DEMO_INCIDENT_ID --> **INC-TBD** from the TEST range, rewind about 60 minutes, step forward to the first High risk, show the signals, the recommendation and the Advisor's warning, then step to the real onset: <!-- DEMO_LEAD_TIME --> **TBD** minutes of warning.
- Follow the Time Machine part of `demo_script.md` (from 3:40).
- End on the onset screen. Last line: "A warning before onset, with a reason and a next step, on your own hardware."

# Demo script (5 minutes)

A live walk through the dashboard: Home -> Explore -> Anomalies -> Incidents -> Risk -> Ask Advisor -> Time Machine.
Times are from the start of the demo. "Click" is what the presenter does, "Say" is what we say, more or less word for word.
Numbers in `<!-- ... -->` comments are filled in after the final Day 2 run. Fill every **TBD** before the demo.

If the talk uses slides first (see `presentation_outline.md`), skip to the Time Machine part at 3:40 and use about 90 seconds.

## Before the demo (10 minutes earlier)

- Run the full pipeline once: `python -m src.day1.run_day1`, then `python -m src.day2.run_day2`. Do not use test mode.
- Start Ollama and warm up the model: ask the Advisor one question before the demo. The first answer is slow because the model has to load.
- Start the dashboard: `streamlit run app/Home.py` (or `docker compose --profile llm up -d`). Open http://localhost:8501, zoom the browser to about 125%, close other tabs.
- On the Risk page set the alert budget to 3 per day.
- Pick the Time Machine incident in advance: a TEST incident where we warned early. Write its ID here: <!-- DEMO_INCIDENT_ID --> **INC-TBD**. Also note one TEST incident we missed, in case someone asks: <!-- DEMO_MISSED_INCIDENT_ID --> **INC-TBD**.
- Backup plan: if Ollama does not answer, set `LOGPULSE_LLM_PROVIDER=rules` in `.env` and restart the dashboard. The answers get plainer but still cite evidence IDs. Keep a screen recording of the whole demo in case the laptop fails.

## 0:00 to 0:30, Home

Click: nothing, the Home page is already open.

Say:
- "On call engineers drown in alerts. This is the log of the Blue Gene/L supercomputer: 4.7 million lines over seven months, 348,000 of them alert lines. Nobody reads that."
- "LogPulse turns it into a short list, warns before a new incident starts, and says what to do. It runs on one laptop, with a local LLM, so the data can stay on premise."
- Point at the three numbers: "We warn a median of <!-- HEADLINE_LEAD_TIME --> **TBD** minutes before onset, we go from <!-- HEADLINE_ALERT_REDUCTION --> **TBD**, and the Skeptic cuts false alarms from <!-- HEADLINE_FALSE_ALARMS --> **TBD** to **TBD** a day."

## 0:30 to 1:00, Explore

Click: `1 Explore` in the sidebar. Scroll to "From raw line to structured data".

Say:
- "The Reader agent cleans every line with regex, Drain3 groups the lines into 1,125 templates, and a small embedding model, MiniLM, merges templates that mean the same thing. That leaves 336 event types."
- "This is rules plus a pretrained embedding model. No LLM is needed for this part."

## 1:00 to 1:40, Anomalies

Click: `2 Anomalies`. Show the timeline, then pick one confirmed anomaly under "Look inside one anomaly".

Say:
- "The Doctor flags unusual 5 minute windows with two methods: a robust z score against recent history, and an Isolation Forest. It flags 3.4% of all windows."
- "Then the Skeptic, which is four plain rules, checks every flag: does it persist, do both detectors agree, is it unusual for this hour of the day, is it just a flood of routine lines. The grey dots are what it threw away."
- "Every anomaly has an ID and the real log lines behind it, so an engineer can check us."

## 1:40 to 2:20, Incidents

Click: `3 Incidents`. Pick <!-- DEMO_INCIDENT_ID --> **INC-TBD** (the same incident as in the Time Machine), or any large TEST incident.

Say:
- "The Detective explains an incident: the event timeline, how it spread from rack to midplane to node card to node, and how many nodes were hit."
- "This is the root cause candidate. We call it a candidate on purpose: it is the earliest unusual event before onset, which is a statistical link, not proof."
- Point at the evidence graph: "Events and locations as a graph, each node links back to evidence."

## 2:20 to 3:00, Risk

Click: `4 Risk`. Move the alert budget slider from 3 to 1, then to 5, then back to 3.

Say:
- "The Forecaster is a gradient boosted tree model. It predicts whether a NEW incident starts in the next 60 minutes. It trained only on the first 60% of the time range; these are the last 20%, which it never saw."
- "The engineer chooses how many warnings a day they accept. At 1 a day we catch <!-- BUDGET_1_RECALL --> **TBD**% of incidents before onset, at 3 a day <!-- BUDGET_3_RECALL --> **TBD**%, at 5 a day <!-- BUDGET_5_RECALL --> **TBD**%."
- "We compare against two simple baselines: counting severe lines, and 'an incident happened in the last 6 hours'. <!-- BASELINE_SENTENCE: one sentence, how much better or worse we are --> **TBD**"

## 3:00 to 3:40, Ask Advisor

Click: `5 Ask Advisor`. Type the first question, wait for the answer, then click or copy one evidence ID from the answer.

Questions to use (tested before the demo):
1. "What happened in <!-- DEMO_INCIDENT_ID --> INC-TBD and what should I do first?"
2. Backup: "Which midplane should I check first right now, and why?"

Say:
- "The Advisor answers in plain English and every claim points to an evidence ID. Here it cites **TBD**, and that is the same incident we just looked at."
- "By default this is a 3 billion parameter model running locally in Ollama. Nothing left this laptop. If no LLM is reachable it falls back to rule based answers, so the demo never dies."

## 3:40 to 5:00, Time Machine

Click: `6 Time Machine`. Pick <!-- DEMO_INCIDENT_ID --> **INC-TBD**. Rewind to about 60 minutes before onset. Step forward in 5 minute steps, pausing on the first High risk step. Then step to the onset.

Say:
- "This is the part we care about most. We pick a real incident from the test period and go back in time, to before anything was broken."
- At about -60 minutes: "Risk is Low. Nothing unusual yet."
- At the first High step (<!-- DEMO_FIRST_HIGH_MINUTES --> **TBD** minutes before onset): "Here the risk goes High. These are the signals behind it, this is the midplane to look at, and this is what the Recommender says to do first. This is the Advisor's warning at that moment."
- At the onset: "And this is when the incident really started. We would have had <!-- DEMO_LEAD_TIME --> **TBD** minutes of warning."
- Close: "On BGL every alert line is FATAL or FAILURE, so catching an incident while it happens is easy. The useful part is this: a warning before onset, with a reason and a next step, on your own hardware. Thank you."

## If someone asks

- "Does it always work?" No. Open the missed incident <!-- DEMO_MISSED_INCIDENT_ID --> **INC-TBD** in the Time Machine and show it. At 3 warnings a day we miss <!-- BUDGET_3_MISSED --> **TBD**% of TEST incidents.
- "Did you train on the test data?" No. Strict time split 60/20/20. Labels only grade, except the Forecaster, which trains on the TRAIN range only. Thresholds and calibration use the validation range.
- "Is the root cause real?" It is a candidate. We have no repair records from the BGL operators.
- "Why does the test set look different?" Train incidents are 76% kernel, test incidents 73% application / job. We report forecast results per category in the README (from `forecast_eval.json`).

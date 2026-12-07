# Resume here (paused 2026-12-08, about 00:25)

Paste this into Claude Code from `D:\BSGWin`:
`Read docs/RESUME_TOMORROW.md and docs/OVERNIGHT_LOG.md, then continue from "Next steps".`

## State at pause
* Last local commit: see `git log --oneline -3` (WIP commit "Pause: save Day 2 work in progress"). Nothing pushed since Stage A.
  `origin` = Lakshan-Chandrasekar/bosch-ftw has only up to "Fix noisy Doctor and Skeptic rules".
* Full data outputs in `data/processed/` are current for: Day 1, incidents, Detective (correlations, precursors,
  evidence graphs), Forecaster (forecast_features, predictions, forecast_eval, models), Recommender (recovery_stats,
  recommendations, produced before predictions existed, so NO preventive recommendations yet).
* pytest: 54 passed, 1 skipped (Advisor tests skip until advisor_agent.py exists).

| Part | File | Status |
|---|---|---|
| Stage A fixes | src/day1/doctor_agent.py, skeptic_agent.py, metrics.py | done |
| Incidents | src/day2/incidents.py | done (525 incidents: 337 train / 99 val / 89 test) |
| Detective | src/day2/detective_agent.py | done, full run 20 s |
| Forecaster | src/day2/forecaster_agent.py, src/evaluation/forecast_metrics.py | done |
| Playbook + Recommender | config/playbook.yaml, src/day2/recommender_agent.py | written (agent stopped while polishing one wording); rerun needed after predictions to add preventive items |
| Evidence store | src/day2/evidence_store.py | written (643 lines), not yet reviewed |
| Advisor | src/day2/advisor_agent.py, src/day2/prompts/advisor.md | advisor_agent.py EMPTY (agent stopped before writing it); prompt file exists |
| Orchestrator | src/orchestrator/graph.py, src/day2/run_day2.py | written, replay tested; full batch run not yet done (needs advisor) |
| Docker, README, demo script, slide outline | Dockerfile, docker-compose.yml, README.md, docs/*.md | written; Docker NOT installed here, untested; placeholders to fill |
| Tests | tests/ | 54 pass; my no lookahead + replay tests pass |
| Dashboard | app/Home.py done (AppTest OK); 1_Explore, 2_Anomalies from Day 1 | 3_Incidents, 4_Risk, 5_Ask_Advisor, 6_Time_Machine EMPTY |
| Reports | docs/make_reports.py | not started |

## Next steps (in order)
1. Review `src/day2/evidence_store.py` and `src/day2/recommender_agent.py` (written by stopped agents).
2. Write `src/day2/advisor_agent.py` (spec: rules fallback first; providers ollama / anthropic / openai via config `llm`
   and env vars LOGPULSE_LLM_PROVIDER, OLLAMA_URL, OLLAMA_MODEL, ANTHROPIC_API_KEY, OPENAI_API_KEY; `Advisor(cfg, store,
   provider).answer(question, as_of)` returns answer, mode, evidence_ids, evidence, tool_calls; CLI `--selftest`).
3. Rerun the Recommender (adds preventive items for High predictions): `python -m src.day2.recommender_agent`.
4. Full batch: `python -m src.day2.run_day2 --from detective`, check run_summary.json `agents`.
5. Dashboard pages 3_Incidents, 4_Risk (budget slider reusing forecast_metrics; must match forecast_eval at budget 3),
   5_Ask_Advisor, 6_Time_Machine (uses `src.orchestrator.graph.run_replay`; replay_index.json lists test incidents).
   Shared look: app/style.py. Verify every page with streamlit AppTest.
6. Time Machine on 2 real test incidents: report lead time honestly (including zero).
7. docs/make_reports.py (reportlab, Times, black text, thin black table borders, NO hyphens, assert it):
   Milestone2 regenerated, Milestone3_Predict_and_Recommend, End_to_End_Demonstration, numbers read from JSON.
8. Fill placeholders in README.md, docs/demo_script.md, docs/presentation_outline.md from the JSON files.
9. pytest, deliverables checklist, final numbers table, summary at top of OVERNIGHT_LOG.md, commit (no push).

## Key numbers so far (full log)
* Day 1 Doctor flags 3.4% of windows. Confirmed + downgraded: precision 0.696, incident recall 0.857 (test range 0.664 / 0.865).
* Forecaster, 60 min ahead, test range, 3 alerts/day: 18 of 89 incidents warned (20%), median lead 28 min,
  3.1 false alarms/day. Baselines at the same budget: severe count 1%, recent incident 3%. At 5/day: 28% vs 24%.
  PR AUC 0.092 vs base rate 0.088 (weak ranking overall).

"""LogPulse Day 1 dashboard.  streamlit run app.py"""
import json
from pathlib import Path

import pandas as pd
import plotly.io as pio
import streamlit as st

OUT = Path("outputs")
st.set_page_config(page_title="LogPulse Day 1", layout="wide")


def load_json(name):
    p = OUT / name
    return json.loads(p.read_text()) if p.exists() else None


@st.cache_data
def load_parquet(name, mtime):
    return pd.read_parquet(OUT / name)


def parquet(name):
    p = OUT / name
    return load_parquet(name, p.stat().st_mtime) if p.exists() else None


def chart(path):
    p = Path(path).with_suffix(".json")
    if p.exists():
        st.plotly_chart(pio.from_json(p.read_text(encoding="utf-8")), width="stretch")


eda = load_json("eda.json")
if eda is None:
    st.error("No outputs yet. Run: python run_day1.py")
    st.stop()

st.title("LogPulse: BGL early warnings (Day 1)")
st.caption(f"Run: **{eda['run']}** · {eda['time_start']} to {eda['time_end']} · "
           f"train = first 60% of time (until {eda['train_end']}), test = last 40%")

tab_names = ["Exploration"]
tabs = dict(zip(tab_names, st.tabs(tab_names)))

with tabs["Exploration"]:
    c = st.columns(4)
    c[0].metric("Lines read", f"{eda['lines_read']:,}")
    c[1].metric("Parsed", f"{eda['parsed_lines']:,}")
    c[2].metric("Quarantined", f"{eda['quarantined_lines']:,}")
    c[3].metric("Time range (days)", eda["time_range_days"])
    c = st.columns(4)
    c[0].metric("Unique nodes", f"{eda['unique_nodes']:,}")
    c[1].metric("Drain3 templates", f"{eda['templates']:,}")
    c[2].metric("Lines per template", eda["compression_lines_per_template"])
    c[3].metric("5-min windows", f"{eda['windows']:,}")
    c = st.columns(4)
    c[0].metric("Alert lines (label)", f"{eda['alert_lines']:,}")
    c[1].metric("Normal lines (label)", f"{eda['normal_lines']:,}")
    c[2].metric("FATAL lines", f"{eda['fatal_lines']:,}")
    c[3].metric("FATAL labelled normal", f"{eda['fatal_labelled_normal']:,}")
    st.info(f"{eda['fatal_labelled_normal']:,} of {eda['fatal_lines']:,} FATAL lines carry the normal label, and "
            f"{eda['alert_lines_not_error_like']:,} alert lines are not FATAL/ERROR/SEVERE/FAILURE. "
            "Severity alone is not the same as an alert.")
    chart(eda["charts"]["volume_hourly"])
    left, right = st.columns(2)
    with left:
        chart(eda["charts"]["level_counts"])
        st.dataframe(pd.Series(eda["component_counts"], name="lines").rename_axis("component"))
    with right:
        chart(eda["charts"]["top_error_nodes"])
        st.dataframe(pd.Series(eda["alert_categories"], name="lines").rename_axis("alert category"))
    chart(eda["charts"]["top_templates"])
    cat = parquet("template_catalog.parquet")
    if cat is not None:
        st.subheader("Template catalog")
        st.dataframe(cat, height=300)

import streamlit as st
import pandas as pd
import os
import json

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE_DIR, "config.json")

with open(CONFIG_PATH, "r") as f:
    CONFIG = json.load(f)

WEIGHTS = CONFIG["weights"]
HUB_LOCATIONS = CONFIG["hub_locations"]
SENIOR_TITLES = CONFIG["senior_titles"]
SCIENCE_KEYWORDS = CONFIG["science_keywords"]
COMPANY_KEYWORDS = CONFIG["company_keywords"]
st.set_page_config(
    page_title="Lead Scoring Engine",
    layout="wide"
)

st.title("🔬 Lead Scoring Tool – 3D In-Vitro Models")
st.write(
    "This tool prioritizes potential customers using explainable rules "
    "and calibrated probability bands."
)
def calculate_score(row):
    score = 0
    breakdown = []

    # Role Fit
    if any(t in row["Title"] for t in SENIOR_TITLES):
        score += WEIGHTS["role_fit"]
        breakdown.append(f"Role Fit (+{WEIGHTS['role_fit']})")

    # Scientific Intent
    if any(k in row["Key Signal"].lower() for k in SCIENCE_KEYWORDS):
        score += WEIGHTS["scientific_intent"]
        breakdown.append(f"Scientific Intent (+{WEIGHTS['scientific_intent']})")

    # Company Readiness
    if any(k in row["Key Signal"].lower() for k in COMPANY_KEYWORDS):
        score += WEIGHTS["company_intent"]
        breakdown.append(f"Company Intent (+{WEIGHTS['company_intent']})")

    # Location
    if row["Location"] in HUB_LOCATIONS:
        score += WEIGHTS["location"]
        breakdown.append(f"Hub Location (+{WEIGHTS['location']})")

    return min(score, 100), ", ".join(breakdown)

def probability_band(score):
    if score >= 80:
        return "Very High (90%+)"
    elif score >= 60:
        return "High (60–80%)"
    elif score >= 40:
        return "Medium (40–60%)"
    else:
        return "Low (<40%)"

uploaded_file = st.file_uploader(
    "📂 Upload Leads CSV",
    type=["csv"]
)

if uploaded_file:
    df = pd.read_csv(uploaded_file)

    required_columns = [
        "Name", "Title", "Company",
        "Location", "HQ",
        "Key Signal", "LinkedIn"
    ]

    if not all(col in df.columns for col in required_columns):
        st.error("CSV is missing one or more required columns.")
        st.stop()


    scores = df.apply(calculate_score, axis=1, result_type="expand")
    df["Propensity Score"] = scores[0]
    df["Score Breakdown"] = scores[1]
    df["Probability Band"] = df["Propensity Score"].apply(probability_band)

    # Initial ranking
    df = df.sort_values(by="Propensity Score", ascending=False)
    df["Rank"] = range(1, len(df) + 1)
    st.sidebar.header("🔎 Filters")
    band_options = [
        "All",
        "Very High (90%+)",
        "High (60–80%)",
        "Medium (40–60%)",
        "Low (<40%)"
    ]

    selected_band = st.sidebar.selectbox(
        "Probability Band",
        options=band_options,
        index=0
    )

    min_score = st.sidebar.slider(
        "Minimum Probability Score (0–100)",
        min_value=0,
        max_value=100,
        value=60,
        step=5
    )
    st.sidebar.caption("60+ ≈ High, 80+ ≈ Very High")

    search = st.sidebar.text_input(
        "Search (Name, Title, Company, Location)"
    )


    df = df[df["Propensity Score"] >= min_score]
    if selected_band != "All":
        df = df[df["Probability Band"] == selected_band]

    if search:
        search = search.lower()
        df = df[
            df.apply(
                lambda row: search in (
                    str(row["Name"]) +
                    str(row["Title"]) +
                    str(row["Company"]) +
                    str(row["Location"])
                ).lower(),
                axis=1
            )
        ]

    # Re-rank after filtering
    df = df.reset_index(drop=True)
    df["Rank"] = range(1, len(df) + 1)

    st.caption(f"Showing {len(df)} qualified leads")

    display_cols = [
        "Rank",
        "Name",
        "Title",
        "Company",
        "Location",
        "HQ",
        "Propensity Score",
        "Probability Band",
        "Score Breakdown",
        "LinkedIn"
    ]

    st.dataframe(df[display_cols], use_container_width=True)

    st.download_button(
        label="⬇️ Download Ranked CSV",
        data=df[display_cols].to_csv(index=False),
        file_name="ranked_leads.csv",
        mime="text/csv"
    )

else:
    st.info("Please upload your leads CSV to begin.")

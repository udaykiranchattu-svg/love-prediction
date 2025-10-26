import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime

# Simple deterministic "fun" predictor for demonstration only.
# IMPORTANT: This is an entertainment toy. It does NOT predict real romance.

st.set_page_config(page_title="Love Predictor (By Style)", layout="centered")
st.title("❤️ Love-by-Style Predictor — (For Fun Only)")
st.caption("Enter non-sensitive info. This app is purely for entertainment and learning.")

with st.expander("How this works (short)"):
    st.write(
        """
        The app maps user inputs (age, dressing style, looks rating, name-length, and a few preferences)
        to a simple score using handcrafted weights. It returns a "likelihood" percentage and a short
        textual explanation. This is not a real predictor — it's a toy you can extend or replace with
        a trained model if you have labelled data.
        """
    )


with st.form(key="love_form"):
    st.subheader("Your profile")
    name = st.text_input("Name (first name is enough)")
    age = st.number_input("Age", min_value=13, max_value=100, value=20, step=1)
    gender = st.selectbox("Gender", options=["Prefer not to say", "Male", "Female", "Other"])

    st.subheader("Style & Looks")
    dressing_style = st.selectbox(
        "Dressing style",
        options=[
            "Casual",
            "Formal",
            "Street/Urban",
            "Sporty",
            "Bohemian/Artsy",
            "Trendy/Fashion-forward",
            "Simple/Minimal",
            "Vintage/Retro"
        ],
    )

    looks = st.slider("Looks (subjective rating) — 1 worst to 10 best", 1, 10, 6)
    grooming = st.slider("Grooming (neatness & hygiene) — 1 to 10", 1, 10, 7)

    st.subheader("Personality & Preferences")
    outgoing = st.select_slider("Outgoingness", options=["Reserved", "Balanced", "Outgoing"])  
    shared_interests = st.multiselect(
        "Interests (check those that apply)",
        options=["Music", "Sports", "Movies", "Gaming", "Reading", "Travel", "Coding", "Food"]
    )

    submit = st.form_submit_button("Predict love-likelihood")

# --- Scoring logic (toy) ---

def style_score(style: str) -> float:
    mapping = {
        "Casual": 0.8,
        "Formal": 0.9,
        "Street/Urban": 0.85,
        "Sporty": 0.8,
        "Bohemian/Artsy": 0.87,
        "Trendy/Fashion-forward": 0.95,
        "Simple/Minimal": 0.82,
        "Vintage/Retro": 0.84,
    }
    return mapping.get(style, 0.8)


def outgoing_score(val: str) -> float:
    return {"Reserved": 0.8, "Balanced": 0.9, "Outgoing": 0.95}.get(val, 0.9)


def name_score(name: str) -> float:
    # silly proxy: longer names sometimes get a small boost (arbitrary)
    if not name:
        return 0.9
    length = len(name.strip())
    return 0.9 + min(0.05, length * 0.005)


def interest_score(interests: list) -> float:
    # more shared interests -> slightly higher chance
    return 0.9 + min(0.1, 0.02 * len(interests))


def age_compatibility(age_val: int) -> float:
    # this toy function prefers ages between 20 and 30 (arbitrary)
    if age_val < 18:
        return 0.8
    if 18 <= age_val <= 30:
        return 1.0
    if 31 <= age_val <= 45:
        return 0.95
    return 0.9


def compute_score(name, age, dressing_style, looks, grooming, outgoing, interests):
    # Each sub-score is between 0 and ~1.1. We combine and map to percentage.
    s_style = style_score(dressing_style)
    s_looks = (looks / 10)  # 0.1 - 1.0
    s_groom = (grooming / 10)
    s_out = outgoing_score(outgoing)
    s_name = name_score(name)
    s_interest = interest_score(interests)
    s_age = age_compatibility(age)

    # weights (handcrafted)
    weights = {
        "style": 0.18,
        "looks": 0.25,
        "groom": 0.2,
        "out": 0.12,
        "name": 0.02,
        "interest": 0.13,
        "age": 0.1,
    }

    raw = (
        s_style * weights["style"]
        + s_looks * weights["looks"]
        + s_groom * weights["groom"]
        + s_out * weights["out"]
        + s_name * weights["name"]
        + s_interest * weights["interest"]
        + s_age * weights["age"]
    )

    # Map raw (approx 0.7 - 1.05) to 0-100
    pct = (raw - 0.6) / (1.1 - 0.6)  # normalize roughly
    pct = np.clip(pct, 0.01, 0.99)
    return int(pct * 100), {
        "style": round(s_style, 2),
        "looks": round(s_looks, 2),
        "groom": round(s_groom, 2),
        "outgoing": round(s_out, 2),
        "name": round(s_name, 2),
        "interests": round(s_interest, 2),
        "age": round(s_age, 2),
        "raw": round(raw, 3),
    }

# --- Run prediction when submitted ---
if submit:
    score_pct, breakdown = compute_score(name, age, dressing_style, looks, grooming, outgoing, shared_interests)

    st.markdown("### Result")
    st.metric(label="Estimated love-likelihood (toy)", value=f"{score_pct}%")

    st.write("**Breakdown (internal scores)**")
    st.json(breakdown)

    # Textual explanation (honest & strict)
    st.write("**Short explanation**")
    expl = []
    if appearance := (breakdown["looks"] + breakdown["groom"]) / 2:
        if appearance > 0.8:
            expl.append("Your grooming and looks score positively — presentation helps initial attraction.")
        else:
            expl.append("Consider improving grooming/presentation — it influences first impressions.")

    if breakdown["style"] > 0.88:
        expl.append("Your dressing style fits well with widely-liked styles — that's a plus.")
    else:
        expl.append("Your dressing style may be niche; authenticity > forced trends.")

    if len(shared_interests) >= 2:
        expl.append("You share multiple interests — shared hobbies help build connections.")
    elif len(shared_interests) == 1:
        expl.append("One shared interest is a good start — try deep conversations about it.")
    else:
        expl.append("Try exploring or discussing common interests to connect better.")

    expl.append("Remember: mutual respect, communication and personality matter far more than this toy score.")

    for p in expl:
        st.write("- ", p)

    # Optionally save to a local CSV (user's choice)
    if st.checkbox("Save this result locally (append to local CSV)"):
        row = {
            "timestamp": datetime.now().isoformat(),
            "name": name,
            "age": age,
            "gender": gender,
            "dressing_style": dressing_style,
            "looks": looks,
            "grooming": grooming,
            "outgoing": outgoing,
            "interests": ";".join(shared_interests),
            "score_pct": score_pct,
        }
        df = pd.DataFrame([row])
        try:
            df.to_csv("love_predictions.csv", mode="a", header=not pd.io.common.file_exists("love_predictions.csv"), index=False)
            st.success("Saved to love_predictions.csv in the app folder.")
        except Exception as e:
            st.error(f"Could not save: {e}")

# Footer
st.markdown("---")
st.caption("This app is a small educational demo. Do not use it to make important life decisions.")

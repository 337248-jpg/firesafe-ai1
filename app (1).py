"""
FireSafe AI - Smart Fire Prevention Assistant

A beginner-friendly Streamlit app. Same process as HelpDeskAI:
  1. The user fills in a form          (INPUTS)
  2. A small AI model makes a prediction (AI)
  3. The app shows what to do next      (OUTPUT)

Run it with:   python -m streamlit run app.py
"""

from pathlib import Path

import pandas as pd
import streamlit as st
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

st.set_page_config(page_title="FireSafe AI", page_icon="🔥")

# ---------------------------------------------------------------------------
# 1. SETTINGS - change these if you add or rename questions
# ---------------------------------------------------------------------------
DATA_FILE = Path(__file__).parent / "data" / "home_fire_examples.csv"

# The columns the AI model learns from (they must match the CSV file)
FEATURES = [
    "cooking_unattended",
    "open_flames",
    "space_heaters",
    "power_strips",
    "smoke_alarm_tested",
    "extinguisher",
]

# Friendly names, used in the "How does the AI work?" section
FEATURE_NAMES = {
    "cooking_unattended": "Unattended cooking",
    "open_flames": "Open flames",
    "space_heaters": "Space heaters",
    "power_strips": "Power strips",
    "smoke_alarm_tested": "Smoke alarm tested",
    "extinguisher": "Fire extinguisher",
}

# The form gives words; the model needs numbers
FREQUENCY = {"Never": 0, "Sometimes": 1, "Often": 2}
YES_NO = {"Yes": 1, "No": 0}

# Starting answers for the form, and the example from the project slides
DEFAULT_ANSWERS = {
    "cooking": "Never",
    "flames": "Never",
    "heaters": 0,
    "strips": 1,
    "alarm": "Yes",
    "extinguisher": "Yes",
}
EXAMPLE_ANSWERS = {
    "cooking": "Sometimes",
    "flames": "Never",
    "heaters": 2,
    "strips": 4,
    "alarm": "No",
    "extinguisher": "No",
}


# ---------------------------------------------------------------------------
# 2. THE AI MODEL - learns from the example homes in the CSV file
# ---------------------------------------------------------------------------
@st.cache_resource
def train_model():
    """Train a random forest once, then reuse it."""
    data = pd.read_csv(DATA_FILE)
    X = data[FEATURES]
    y = data["risk"]

    # Keep 25% of the examples hidden so we can test the model fairly
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )
    # A random forest is a group of decision trees that vote on the answer
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    accuracy = model.score(X_test, y_test)
    return model, accuracy, data


# ---------------------------------------------------------------------------
# 3. HAZARDS AND FIXES - simple safety rules, worst problems first
# ---------------------------------------------------------------------------
def find_hazards(a):
    """Return a list of (points, hazard, fix). More points = fix it sooner."""
    found = []

    if a["cooking_unattended"] > 0:
        points = 3 if a["cooking_unattended"] == 1 else 6
        found.append((points, "Unattended cooking",
                      "Stay in the kitchen while the stove or oven is on, or set a timer."))

    if a["open_flames"] > 0:
        points = 1.5 if a["open_flames"] == 1 else 3
        found.append((points, "Open flames left burning",
                      "Blow out candles and put out fireplace embers before you leave the room or go to bed."))

    if a["space_heaters"] > 0:
        found.append((1.5 * a["space_heaters"], "Space heaters",
                      "Keep heaters 3 feet (1 meter) from anything that can burn, and plug them straight into a wall outlet."))

    if a["power_strips"] > 2:
        found.append((0.75 * (a["power_strips"] - 2), "Overloaded power strips",
                      "Unplug what you are not using, and never plug heaters into a power strip."))

    if a["smoke_alarm_tested"] == 0:
        found.append((3, "Smoke alarms not tested",
                      "Press the test button on every alarm today, then test them once a month."))

    if a["extinguisher"] == 0:
        found.append((2, "No fire extinguisher",
                      "Keep a small extinguisher near the kitchen and learn how to use it."))

    return sorted(found, key=lambda item: item[0], reverse=True)


# ---------------------------------------------------------------------------
# 4. FORM HELPERS
# ---------------------------------------------------------------------------
for key, value in DEFAULT_ANSWERS.items():
    st.session_state.setdefault(key, value)


def load_example():
    st.session_state.update(EXAMPLE_ANSWERS)


# ---------------------------------------------------------------------------
# 5. THE APP SCREEN
# ---------------------------------------------------------------------------
model, accuracy, training_data = train_model()

st.title("FireSafe AI")
st.caption("Smart Fire Prevention Assistant")
st.write(
    "Answer six quick questions about your home. The AI rates your fire risk "
    "and gives you a checklist of what to fix first."
)

with st.sidebar:
    st.header("About")
    st.write("A learning project built with Python, Streamlit and scikit-learn.")
    st.button("Load an example home", on_click=load_example)
    st.caption("Not a substitute for a professional fire safety inspection.")

# --- INPUTS ---
with st.form("home_form"):
    left, right = st.columns(2)
    with left:
        st.selectbox("Do you leave cooking unattended?", list(FREQUENCY), key="cooking")
        st.selectbox("Do you leave candles or open flames burning?", list(FREQUENCY), key="flames")
        st.number_input("How many space heaters do you use?", min_value=0, max_value=6, step=1, key="heaters")
        st.number_input("How many power strips are in use?", min_value=0, max_value=12, step=1, key="strips")
    with right:
        st.radio("Were your smoke alarms tested in the last 6 months?", list(YES_NO), horizontal=True, key="alarm")
        st.radio("Do you keep a fire extinguisher at home?", list(YES_NO), horizontal=True, key="extinguisher")
    submitted = st.form_submit_button("Check my fire risk", type="primary")

# --- AI PREDICTION ---
if submitted:
    answers = {
        "cooking_unattended": FREQUENCY[st.session_state["cooking"]],
        "open_flames": FREQUENCY[st.session_state["flames"]],
        "space_heaters": st.session_state["heaters"],
        "power_strips": st.session_state["strips"],
        "smoke_alarm_tested": YES_NO[st.session_state["alarm"]],
        "extinguisher": YES_NO[st.session_state["extinguisher"]],
    }
    row = pd.DataFrame([answers])[FEATURES]
    st.session_state["result"] = {
        "level": model.predict(row)[0],
        "confidence": model.predict_proba(row)[0].max(),
        "hazards": find_hazards(answers),
    }

# --- OUTPUT ---
result = st.session_state.get("result")
if result:
    st.divider()
    st.subheader("Your results")

    show_level = {"Low": st.success, "Medium": st.warning, "High": st.error}[result["level"]]
    show_level(f"Risk level: {result['level'].upper()}")
    st.caption(f"The model is {result['confidence']:.0%} sure of this rating.")

    st.subheader("Top hazards")
    if result["hazards"]:
        for _, hazard, _ in result["hazards"][:3]:
            st.markdown(f"- **{hazard}**")
    else:
        st.write("No major hazards found. Keep up the good habits.")

    st.subheader("Action checklist")
    if result["hazards"]:
        st.caption("Start at the top. The most important fix is first.")
        for number, (_, hazard, fix) in enumerate(result["hazards"], start=1):
            st.checkbox(f"**{hazard}.** {fix}", key=f"fix_{number}")
    else:
        st.write("Nothing to fix right now.")

# --- HOW IT WORKS ---
with st.expander("How does the AI work?"):
    st.write(
        "The risk level comes from a random forest model, which is a group of "
        "decision trees that vote. It learned from "
        f"{len(training_data)} made-up example homes that were labeled Low, Medium "
        "or High. The hazards and fixes come from simple safety rules."
    )
    st.metric("Accuracy on examples it had not seen", f"{accuracy:.0%}")
    st.write("What the model pays the most attention to:")
    importance = pd.Series(model.feature_importances_, index=[FEATURE_NAMES[f] for f in FEATURES])
    st.bar_chart(importance.sort_values(ascending=False))
    st.write("A few of the training examples:")
    st.dataframe(training_data.head(10))
    st.caption("The example data is made up for learning. Replace it with real data to improve the model.")

import streamlit as st
import pandas as pd
from datetime import date
from typing import List, Literal, TypedDict

# ----------------------------
# IVF decision logic
# ----------------------------

DecisionType = Literal["CRITICAL_ALARM", "TRIGGER_READY", "CONTINUE_STIMULATION"]

class Reading(TypedDict):
    date: str
    e2: float
    follicle_sizes: List[float]
    decision: DecisionType
    reasoning: str

ASRM_THRESHOLDS = {
    "e2_critical": 4000.0,   # pg/mL
    "trigger_follicle_mm": 18.0,
    "trigger_follicle_count": 2,
}

def evaluate_cycle(e2: float, follicle_sizes: List[float]) -> Reading:
    e2_crit = ASRM_THRESHOLDS["e2_critical"]
    trig_mm = ASRM_THRESHOLDS["trigger_follicle_mm"]
    trig_count = ASRM_THRESHOLDS["trigger_follicle_count"]

    follicles_18_plus = [f for f in follicle_sizes if f >= trig_mm]

    steps = []

    steps.append(
        f"Estradiol (E2) today is {e2:.0f} pg/mL. "
        f"We compare this to a safety-oriented critical threshold of {e2_crit:.0f} pg/mL "
        f"based on ASRM-style guidance regarding high estradiol and OHSS risk."
    )

    if follicle_sizes:
        steps.append(
            f"There are {len(follicle_sizes)} measured follicles with sizes (mm): "
            f"{', '.join(f'{x:.1f}' for x in follicle_sizes)}."
        )
    else:
        steps.append("No follicle diameters were entered today.")

    steps.append(
        f"We count follicles at or above {trig_mm:.0f} mm (a common trigger-ready "
        f"diameter in many ASRM-based protocols): found {len(follicles_18_plus)}."
    )

    if e2 > e2_crit:
        decision: DecisionType = "CRITICAL_ALARM"
        steps.append(
            f"Because E2 ({e2:.0f} pg/mL) exceeds the {e2_crit:.0f} pg/mL safety "
            f"threshold, we prioritize hyper-response safety and classify the state "
            f"as CRITICAL_ALARM."
        )
    elif len(follicles_18_plus) >= trig_count:
        decision = "TRIGGER_READY"
        steps.append(
            f"E2 is below the critical threshold and at least {trig_count} follicles "
            f"have reached ≥ {trig_mm:.0f} mm, which is consistent with trigger "
            f"eligibility in many ASRM-style stimulation protocols, so we classify "
            f"the state as TRIGGER_READY."
        )
    else:
        decision = "CONTINUE_STIMULATION"
        steps.append(
            f"E2 is below the critical threshold and fewer than {trig_count} follicles "
            f"have reached {trig_mm:.0f} mm. ASRM-style monitoring logic supports "
            f"continuing stimulation with ongoing surveillance, so we classify the "
            f"state as CONTINUE_STIMULATION."
        )

    return {
        "date": str(date.today()),
        "e2": e2,
        "follicle_sizes": follicle_sizes,
        "decision": decision,
        "reasoning": " ".join(steps),
    }

# ----------------------------
# Streamlit app
# ----------------------------

st.set_page_config(page_title="IVF Dashboard - Patient X", layout="wide")

if "readings" not in st.session_state:
    st.session_state["readings"]: List[Reading] = []

if "doctor_approved" not in st.session_state:
    st.session_state["doctor_approved"] = False

if "final_decision" not in st.session_state:
    st.session_state["final_decision"] = None

st.title("IVF Cycle Dashboard – Patient X")

# ---- Sidebar: data entry ----
st.sidebar.header("Enter Today's Monitoring Data")

today = st.sidebar.date_input("Date", value=date.today())
e2_value = st.sidebar.number_input("Estradiol (E2, pg/mL)", min_value=0.0, step=50.0)
follicles_raw = st.sidebar.text_area(
    "Follicle diameters (mm, comma-separated)",
    help="Example: 12.0, 14.5, 18.2, 19.0",
)

if st.sidebar.button("Add / Update Today"):
    # Parse follicle sizes
    follicle_sizes: List[float] = []
    if follicles_raw.strip():
        for token in follicles_raw.split(","):
            token = token.strip()
            if token:
                try:
                    follicle_sizes.append(float(token))
                except ValueError:
                    st.sidebar.error(f"Could not parse follicle size: '{token}'")

    reading = evaluate_cycle(e2_value, follicle_sizes)
    reading["date"] = str(today)

    # Replace or append today's reading
    existing_dates = [r["date"] for r in st.session_state["readings"]]
    if reading["date"] in existing_dates:
        idx = existing_dates.index(reading["date"])
        st.session_state["readings"][idx] = reading
    else:
        st.session_state["readings"].append(reading)

    # New AI recommendation invalidates any prior approval
    st.session_state["doctor_approved"] = False
    st.session_state["final_decision"] = None

    st.sidebar.success("Today's data saved and AI recommendation updated.")

# ---- Main layout ----
col_left, col_right = st.columns([2, 1])

# Left: Estradiol trend
with col_left:
    st.subheader("Estradiol Trend (Patient X)")
    if st.session_state["readings"]:
        df = pd.DataFrame(
            {
                "date": [r["date"] for r in st.session_state["readings"]],
                "Estradiol (pg/mL)": [r["e2"] for r in st.session_state["readings"]],
            }
        ).sort_values("date")
        df = df.set_index("date")
        st.line_chart(df)
    else:
        st.info("No data yet. Enter today's E2 value in the sidebar to begin tracking.")

# Right: AI recommendation + Doctor Approval
with col_right:
    st.subheader("AI Trigger Recommendation")

    if st.session_state["readings"]:
        latest = sorted(st.session_state["readings"], key=lambda r: r["date"])[-1]
        ai_decision = latest["decision"]
        reasoning = latest["reasoning"]

        st.markdown(f"**Latest Date:** {latest['date']}")
        st.markdown(f"**AI Decision:** `{ai_decision}`")

        st.markdown("**Reasoning (Chain-of-Thought based on ASRM-style rules):**")
        st.write(reasoning)

        # Only require explicit doctor approval to finalize TRIGGER_READY
        if ai_decision == "TRIGGER_READY":
            st.markdown("---")
            st.markdown(
                "**Finalization Status:** "
                + ("✅ Approved by doctor." if st.session_state["doctor_approved"] else "⏳ Pending doctor approval.")
            )

            # Big primary Doctor Approval button
            approved = st.button(
                "Doctor Approval (Finalize Trigger Recommendation)",
                type="primary",
                use_container_width=True,
            )

            if approved:
                st.session_state["doctor_approved"] = True
                st.session_state["final_decision"] = "TRIGGER_READY"
                st.success("Doctor has approved the trigger recommendation. Final decision recorded.")
        else:
            # For non-trigger states, we consider AI recommendation final directly
            st.markdown("---")
            st.markdown(
                "**Finalization Status:** "
                f"Automatically finalized as `{ai_decision}` (no trigger decision to approve)."
            )
            st.session_state["final_decision"] = ai_decision

    else:
        st.info("AI recommendation will appear here after you enter at least one day of data.")
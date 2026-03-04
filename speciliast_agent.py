from typing import TypedDict, List, Literal
from langgraph.graph import StateGraph, END

DecisionType = Literal["CRITICAL_ALARM", "TRIGGER_READY", "CONTINUE_STIMULATION"]

class CycleState(TypedDict, total=False):
    # Inputs
    e2: float                          # estradiol level, e.g. pg/mL
    follicle_sizes: List[float]        # list of follicle diameters in mm

    # Outputs
    decision: DecisionType
    reasoning: str

ASRM_THRESHOLDS = {
    "e2_critical": 4000.0,   # pg/mL – user-specified logic
    "trigger_follicle_mm": 18.0,
    "trigger_follicle_count": 2,
}

def evaluate_cycle(state: CycleState) -> CycleState:
    e2 = state["e2"]
    follicles = state["follicle_sizes"]

    e2_crit = ASRM_THRESHOLDS["e2_critical"]
    trig_mm = ASRM_THRESHOLDS["trigger_follicle_mm"]
    trig_count = ASRM_THRESHOLDS["trigger_follicle_count"]

    follicles_18_plus = [f for f in follicles if f >= trig_mm]

    # Build a simple, explicit reasoning trace
    steps: List[str] = []

    steps.append(
        f"E2 level today is {e2:.0f} pg/mL. "
        f"For safety, we compare it to the critical threshold of {e2_crit:.0f} pg/mL "
        f"derived from our ASRM-style monitoring rules for high estradiol and OHSS risk."
    )

    steps.append(
        f"There are {len(follicles)} measurable follicles "
        f"with sizes (mm): {', '.join(f'{x:.1f}' for x in follicles)}."
    )

    steps.append(
        f"We count follicles at or above {trig_mm:.0f} mm (typical trigger-ready size "
        f"in many ASRM-based stimulation protocols): found {len(follicles_18_plus)}."
    )

    # Decision logic
    if e2 > e2_crit:
        decision: DecisionType = "CRITICAL_ALARM"
        steps.append(
            f"Because E2 ({e2:.0f} pg/mL) is above the {e2_crit:.0f} pg/mL safety "
            f"threshold, we prioritize hyper-response safety and route to CRITICAL_ALARM."
        )

    elif len(follicles_18_plus) >= trig_count:
        decision = "TRIGGER_READY"
        steps.append(
            f"E2 is below the critical threshold, and there are at least "
            f"{trig_count} follicles ≥ {trig_mm:.0f} mm, which is consistent with "
            f"trigger eligibility in many ASRM-based protocols, so we classify as TRIGGER_READY."
        )

    else:
        decision = "CONTINUE_STIMULATION"
        steps.append(
            f"E2 is below the critical threshold and fewer than {trig_count} follicles "
            f"have reached {trig_mm:.0f} mm. Under ASRM-style monitoring logic, "
            f"this supports continued stimulation with ongoing surveillance."
        )

    state["decision"] = decision
    state["reasoning"] = " ".join(steps)
    return state

def build_graph():
    graph = StateGraph(CycleState)

    # Single decision node
    graph.add_node("evaluate_cycle", evaluate_cycle)
    graph.set_entry_point("evaluate_cycle")
    graph.add_edge("evaluate_cycle", END)

    return graph.compile()

app = build_graph()



if __name__ == "__main__":
    daily_input: CycleState = {
        "e2": 3500.0,
        "follicle_sizes": [12.0, 15.5, 17.8, 18.2, 19.0],
    }

    result = app.invoke(daily_input)

    print("Decision:", result["decision"])
    print("Reasoning:", result["reasoning"])
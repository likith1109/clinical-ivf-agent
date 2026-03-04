## Clinical AI: Agentic IVF Control Loop

### **Executive summary**

This project explores a stateful AI **control loop** for monitoring ovarian stimulation protocols in IVF cycles. The goal is to track daily biomarkers (Estradiol, Progesterone, follicle dynamics) and reason about safety and trigger readiness using an **agentic workflow** (e.g. LangGraph) with hard guardrails and human-in-the-loop review.

At the current stage, the repository focuses on a **synthetic data generator** you can use to prototype downstream agents and logic safely, without real patient data.

---

### **Repository contents**

- **`synethic_data.py`**: generates synthetic IVF stimulation data for multiple patients over multiple days and writes `synthetic_ivf_patients.csv`.
- **`requirements.txt`**: Python dependencies (`numpy`, `pandas`).
- **`.gitignore`**: ignores Python caches, virtual environments, editor files, `.env`, and generated CSVs.
- **`README.md`**: this document.

---

### **Getting started**

- **Requirements**
  - Python 3.8+
  - `pip` (or `pipx`/`uv` if you prefer)

**1. Clone or download the repo**

```bash
git clone <your-repo-url>
cd IVF-aghentic-loop
```

**2. (Optional) create a virtual environment**

```bash
python -m venv .venv
.\.venv\Scripts\activate  # on Windows
# source .venv/bin/activate  # on macOS / Linux
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

---

### **Running the synthetic data generator**

From the project root:

```bash
python synethic_data.py
```

You should see console output similar to:

```text
Generating synthetic IVF cycles...
Success! <N> daily records generated for 100 patients.
Data saved to synthetic_ivf_patients.csv
```

By default, this produces `synthetic_ivf_patients.csv` in the project directory, where `<N> = num_patients * days` (currently 100 × 12 = 1200).

#### **CSV schema**

Each row is **one patient on one stimulation day** and includes:

- **`Patient_ID`**: string identifier (e.g. `PT-001`).
- **`Day`**: stimulation day (1–12).
- **`Profile`**: one of `OHSS_Risk`, `Normal_Trigger`, `Poor_Responder`.
- **`AFC`**: baseline antral follicle count.
- **`Estradiol_pg_mL`**: estradiol level in pg/mL.
- **`Progesterone_ng_mL`**: progesterone level in ng/mL.
- **`Follicle_1_mm`**–**`Follicle_5_mm`**: sizes (mm) of the top five follicles (lead follicle is `Follicle_1_mm`).

You can load the CSV directly into `pandas`, LangGraph nodes, or any downstream analytics/ML pipeline.

---

### **Configuring the simulation**

Open `synethic_data.py` and adjust:

- **`num_patients`**: size of the simulated cohort.
- **`days`**: number of stimulation days to simulate.
- **`np.random.seed(42)`**: change the seed for a different random draw while preserving reproducibility per seed.
- **Profile growth parameters**: E2 multipliers and follicle growth rates for `OHSS_Risk`, `Normal_Trigger`, `Poor_Responder`.

After changes, rerun `python synethic_data.py` to regenerate the CSV.

---

### **Concept: agentic IVF control loop**

The longer-term vision is a **LangGraph-based state machine** that ingests these daily measurements, applies guideline-inspired rules, and always routes critical decisions through a guardrail and human review.

At a high level:

- **Input**: daily biomarkers and follicle measurements (e.g. from the synthetic CSV or real EHR data).
- **State**: a graph node maintains per-cycle context (baseline AFC, previous days, prior alerts).
- **Guardrail node**: checks for OHSS risk (e.g. E2 > 4000 pg/mL, excessive follicle counts).
- **Clinical decision node**: reasons about trigger readiness (e.g. 2+ follicles ≥ 18 mm) vs. continuing stimulation.
- **Human-in-the-loop**: surfaces states like `CRITICAL_ALARM`, `TRIGGER_READY`, or `CONTINUE_STIMULATION` to a clinician-facing UI for final decision.

```mermaid
graph TD
    classDef input fill:#2b303b,stroke:#a3be8c,stroke-width:2px,color:#fff;
    classDef state fill:#4c566a,stroke:#88c0d0,stroke-width:2px,color:#fff;
    classDef decision fill:#ebcb8b,stroke:#d08770,stroke-width:2px,color:#3b4252;
    classDef critical fill:#bf616a,stroke:#fff,stroke-width:2px,color:#fff;
    classDef success fill:#a3be8c,stroke:#fff,stroke-width:2px,color:#3b4252;
    classDef standard fill:#5e81ac,stroke:#fff,stroke-width:2px,color:#fff;
    classDef human fill:#b48ead,stroke:#fff,stroke-width:2px,color:#fff;

    A[Streamlit UI: Daily Input]:::input --> B[(LangGraph State: Cycle Memory)]:::state
    B --> C{Guardrail Agent: OHSS Check}:::decision
    C -- "E2 > 4000 pg/mL" --> D[State: CRITICAL_ALARM]:::critical
    C -- "Safe Range" --> E{Clinical Agent: Trigger Check}:::decision
    E -- "2+ Follicles >= 18mm" --> F[State: TRIGGER_READY]:::success
    E -- "Continue Growth" --> G[State: CONTINUE_STIMULATION]:::standard
    D --> H{Human-in-the-Loop: Doctor Review}:::human
    F --> H
    G --> H
    H --> I[Dashboard Output]:::input
```

This diagram describes the **intended architecture**; actual LangGraph and Streamlit components are planned, not yet implemented in this repo.

---

### **Future work**

- Implement the LangGraph state machine using the synthetic data as a test harness.
- Build a minimal Streamlit dashboard for daily data entry and visualization.
- Add rule-based and LLM-based nodes for trigger timing, cancellation, and protocol adjustments.
- Package the project for easier deployment and experimentation.

---

### **Clinical disclaimer**

This repository and its synthetic data are **for research, experimentation, and educational purposes only**.  
It is **not** a medical device, does **not** provide medical advice, and **must not** be used to make or support real clinical decisions.

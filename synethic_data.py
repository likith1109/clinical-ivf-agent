import pandas as pd
import numpy as np

# Set seed for reproducibility so your tests don't break every run
np.random.seed(42)

num_patients = 100
days = 12
data = []

print("Generating synthetic IVF cycles...")

for patient_id in range(1, num_patients + 1):
    # Baseline Antral Follicle Count (AFC)
    afc = np.random.randint(5, 30)
    
    # Randomly assign a clinical profile to test your AI's logic branches
    profile_rand = np.random.rand()
    if profile_rand < 0.20:
        profile = "OHSS_Risk"       # Fast growers: E2 will spike > 4000
        e2_multiplier = np.random.uniform(1.4, 1.6) 
        foll_growth = np.random.uniform(2.0, 2.5)
    elif profile_rand < 0.80:
        profile = "Normal_Trigger"  # Ideal response: 2+ follicles > 18mm
        e2_multiplier = np.random.uniform(1.2, 1.35)
        foll_growth = np.random.uniform(1.5, 2.0)
    else:
        profile = "Poor_Responder"  # Slow growth: Might need cycle cancellation
        e2_multiplier = np.random.uniform(1.05, 1.15)
        foll_growth = np.random.uniform(0.5, 1.2)

    # Day 1 Baselines
    e2 = np.random.uniform(30, 50)
    # Simulating the top 5 follicles starting at 4-8mm
    follicles = np.random.uniform(4, 8, size=5) 
    
    for day in range(1, days + 1):
        # Progesterone (P4) stays low initially, might rise slightly near the end
        if day < 9:
            prog = np.random.uniform(0.2, 0.8)
        else:
            prog = np.random.uniform(0.5, 1.5)
        
        # Sort follicles descending so Follicle_1 is always the lead follicle
        follicles_sorted = sorted(follicles, reverse=True)
        
        # Append the daily state
        data.append({
            "Patient_ID": f"PT-{patient_id:03d}",
            "Day": day,
            "Profile": profile,
            "AFC": afc,
            "Estradiol_pg_mL": round(e2, 2),
            "Progesterone_ng_mL": round(prog, 2),
            "Follicle_1_mm": round(follicles_sorted[0], 1),
            "Follicle_2_mm": round(follicles_sorted[1], 1),
            "Follicle_3_mm": round(follicles_sorted[2], 1),
            "Follicle_4_mm": round(follicles_sorted[3], 1),
            "Follicle_5_mm": round(follicles_sorted[4], 1)
        })
        
        # Simulate biological growth for the next day
        # E2 compounds daily; Follicles grow linearly with some random noise
        e2 = (e2 * e2_multiplier) + np.random.uniform(10, 50)
        follicles = np.array(follicles) + foll_growth + np.random.uniform(-0.5, 0.5, size=5)

# Build the DataFrame
df = pd.DataFrame(data)

# Save to CSV for your LangGraph agent to ingest
csv_filename = "synthetic_ivf_patients.csv"
df.to_csv(csv_filename, index=False)

print(f"Success! {len(df)} daily records generated for {num_patients} patients.")
print(f"Data saved to {csv_filename}")
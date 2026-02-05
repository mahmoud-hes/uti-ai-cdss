import streamlit as st

st.set_page_config(page_title="AI UTI Treatment Selector", layout="wide")

st.title("AI-Assisted Antimicrobial Selection for UTI")
st.caption("Prototype clinical decision support system based on EAU Guidelines")

# =========================
# INPUT SECTION
# =========================
st.header("Patient Data")

col1, col2, col3 = st.columns(3)

with col1:
    age = st.number_input("Age", 0, 120, 30)
    sex = st.selectbox("Sex", ["Female", "Male"])
    pregnant = st.selectbox("Pregnant", ["No", "Yes"])
    egfr = st.number_input("eGFR (ml/min)", 0, 150, 90)

with col2:
    fever = st.selectbox("Fever / systemic symptoms", ["No", "Yes"])
    flank_pain = st.selectbox("Flank pain", ["No", "Yes"])
    catheter = st.selectbox("Urinary catheter", ["No", "Yes"])
    recent_abx = st.selectbox("Antibiotics in last 3 months", ["No", "Yes"])

with col3:
    pen_allergy = st.selectbox("Penicillin allergy", ["No", "Yes"])
    nitrites = st.selectbox("Urine nitrites", ["Negative", "Positive"])
    leukocytes = st.selectbox("Leukocytes", ["Negative", "Positive"])

# =========================
# CLASSIFICATION
# =========================
st.header("AI Classification")

if fever == "Yes" or flank_pain == "Yes":
    uti_type = "Systemic UTI (Pyelonephritis)"
elif catheter == "Yes":
    uti_type = "Catheter-Associated UTI"
else:
    uti_type = "Localised UTI (Cystitis)"

st.success(f"Classified as: {uti_type}")

# =========================
# PATHOGEN PROBABILITY (AI)
# =========================
st.header("Most Likely Causative Organisms")

pathogens = {
    "E. coli": 0.7,
    "Klebsiella spp.": 0.1,
    "Proteus spp.": 0.1,
    "Enterococcus spp.": 0.05,
    "Staph. saprophyticus": 0.05
}

if catheter == "Yes":
    pathogens["Enterococcus spp."] += 0.1

if sex == "Female" and age < 40:
    pathogens["Staph. saprophyticus"] += 0.1

sorted_pathogens = sorted(pathogens.items(), key=lambda x: x[1], reverse=True)

for p, prob in sorted_pathogens[:3]:
    st.write(f"• {p} ({int(prob*100)}%)")

# =========================
# ANTIBIOTIC ENGINE
# =========================
st.header("Recommended Antimicrobial Therapy")

recommendations = []
warnings = []

def add_warning(text):
    warnings.append("⚠️ " + text)

if uti_type == "Localised UTI (Cystitis)":
    if egfr >= 30:
        recommendations.append("Nitrofurantoin")
    else:
        add_warning("Nitrofurantoin contraindicated (eGFR < 30)")

    recommendations.append("Fosfomycin trometamol")

    if pregnant == "No":
        recommendations.append("Trimethoprim-sulfamethoxazole")
    else:
        add_warning("Avoid TMP-SMX in pregnancy")

elif uti_type == "Systemic UTI (Pyelonephritis)":
    if recent_abx == "No":
        recommendations.append("Ciprofloxacin / Levofloxacin")
    else:
        add_warning("Fluoroquinolone resistance risk")

    recommendations.append("Ceftriaxone (IV → oral switch)")

elif uti_type == "Catheter-Associated UTI":
    recommendations.append("Third-generation cephalosporin")
    recommendations.append("Piperacillin-tazobactam")

# Allergy filter
if pen_allergy == "Yes":
    recommendations = [abx for abx in recommendations if "cef" not in abx.lower()]
    add_warning("Beta-lactams avoided due to penicillin allergy")

# =========================
# OUTPUT
# =========================
st.subheader("Top Recommendation")
if recommendations:
    st.success(recommendations[0])

st.subheader("Alternative Options")
for abx in recommendations[1:]:
    st.write("• " + abx)

st.subheader("Safety & Stewardship Notes")
for w in warnings:
    st.write(w)

st.info("This system is a clinical decision support prototype and does not replace physician judgment.")
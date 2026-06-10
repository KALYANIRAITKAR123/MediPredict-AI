import pandas as pd
import streamlit as st
import re
from datetime import date
from database import insert_patient, view_patients
from ai_service import generate_health_remark

# ==========================
# PAGE CONFIG
# ==========================

st.set_page_config(
    page_title="MediPredict AI",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================
# SIDEBAR
# ==========================

st.sidebar.title("🏥 MediPredict AI")

menu = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Dashboard",
        "➕ Add Patient",
        "📋 View Patients"
    ]
)

# ==========================
# TITLE
# ==========================

st.title("🏥 MediPredict AI")
st.markdown("### AI-Powered Health Risk Assessment System")

# ==========================
# DASHBOARD
# ==========================

if menu == "🏠 Dashboard":

    st.header("Dashboard")

    records = view_patients()

    total_patients = len(records)

    avg_glucose = 0
    avg_cholesterol = 0

    if total_patients > 0:

        avg_glucose = round(
            sum(row[4] for row in records) / total_patients,
            2
        )

        avg_cholesterol = round(
            sum(row[6] for row in records) / total_patients,
            2
        )

    high_risk_patients = 0

    for row in records:

        glucose_value = row[4]
        haemoglobin_value = row[5]
        cholesterol_value = row[6]

        risk_score = 0

        if glucose_value > 140:
            risk_score += 30

        if haemoglobin_value < 12:
            risk_score += 30

        if cholesterol_value > 200:
            risk_score += 40

        if risk_score >= 70:
            high_risk_patients += 1

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Patients", total_patients)

    with col2:
        st.metric("Average Glucose", avg_glucose)

    with col3:
        st.metric("Average Cholesterol", avg_cholesterol)

    with col4:
        st.metric("High Risk Patients", high_risk_patients)

    st.info(
        "This dashboard provides an overview of patient health records and AI-generated risk assessments."
     )

# ==========================
# ADD PATIENT
# ==========================

elif menu == "➕ Add Patient":

    st.subheader("Patient Health Assessment Form")

    name = st.text_input("Full Name")

    dob = st.date_input("Date of Birth")

    email = st.text_input("Email Address")
    

    glucose = st.number_input(
        "Glucose",
        min_value=0.0
    )

    haemoglobin = st.number_input(
        "Haemoglobin",
        min_value=0.0
    )

    cholesterol = st.number_input(
        "Cholesterol",
        min_value=0.0
    )

    if st.button("Save Patient"):

        if not name:
            st.error("Full Name is required")

        elif not email:
            st.error("Email is required")

        elif not re.match(
            r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$",
            email
        ):

            st.error("Enter a valid email address")

        elif dob >= date.today():
            st.error(
                "Date of Birth cannot be today or future date"
            )

        else:

            risk_score = 0

            if glucose > 140:
                risk_score += 30

            if haemoglobin < 12:
                risk_score += 30

            if cholesterol > 200:
                risk_score += 40

            if risk_score < 30:
                risk_level = "Low"

            elif risk_score < 70:
                risk_level = "Moderate"

            else:
                risk_level = "High"

            remarks = generate_health_remark(
                glucose,
                haemoglobin,
                cholesterol
            )

            insert_patient(
                name,
                str(dob),
                email,
                glucose,
                haemoglobin,
                cholesterol,
                remarks
            )

            st.success(
                "Patient Data Captured Successfully!"
            )

            st.info(
                f"Risk Score: {risk_score}/100"
            )

            if risk_level == "High":
                st.error(
                    f"Risk Level: {risk_level}"
                )

            elif risk_level == "Moderate":
                st.warning(
                    f"Risk Level: {risk_level}"
                )

            else:
                st.success(
                    f"Risk Level: {risk_level}"
                )

# ==========================
# VIEW PATIENTS
# ==========================

elif menu == "📋 View Patients":

    st.subheader("Patient Records")

    search_name = st.text_input(
        "🔍 Search Patient by Name"
    )

    records = view_patients()

    if len(records) == 0:

        st.warning(
            "No patient records found"
        )

    else:

        df = pd.DataFrame(
            records,
            columns=[
                "ID",
                "Full Name",
                "DOB",
                "Email",
                "Glucose",
                "Haemoglobin",
                "Cholesterol",
                "Remarks"
            ]
        )

        if search_name:

            df = df[
                df["Full Name"]
                .str.contains(
                    search_name,
                    case=False,
                    na=False
                )
            ]

        st.dataframe(
            df,
            use_container_width=True
        )

        csv = df.to_csv(index=False)

        st.download_button(
            label="📥 Download Patient Records",
            data=csv,
            file_name="MediPredict_Patient_Records.csv",
            mime="text/csv"
        )
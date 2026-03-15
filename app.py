from __future__ import annotations

# pyright: reportMissingImports=false

import json
import os
import tempfile
import streamlit as st
from dotenv import load_dotenv

from screening_engine import (
    Application,
    evaluate_application,
    evaluate_application_with_ai,
    generate_followup_email,
    process_applications_csv,
)

# Load .env file
load_dotenv()

st.set_page_config(page_title="Vriddhikar Screening Agent", page_icon="V", layout="wide")

st.title("Vriddhikar Application Screening Agent")
st.caption("AI-powered candidate screening with OpenAI integration")

tab1, tab2, tab3 = st.tabs(["Single Application (AI)", "Batch CSV Processing (AI)", "Local Scoring (No AI)"])

with tab1:
    st.subheader("Evaluate One Application (Using AI)")
    c1, c2 = st.columns(2)

    with c1:
        name = st.text_input("Name", value="Ananya Shah")
        email = st.text_input("Email", value="ananya@example.com")
        role = st.selectbox(
            "Role Applied",
            options=[
                "Program Management Intern",
                "Research Intern",
                "Operations Intern",
                "Communications Intern",
            ],
            index=0,
        )
        availability = st.text_input("Availability", value="20 hours/week for 6 months")

    with c2:
        skills = st.text_area(
            "Skills",
            value="Excel, stakeholder communication, event coordination",
            height=90,
        )
        experience = st.text_area(
            "Experience",
            value="Led college community project with 120 students",
            height=90,
        )
        motivation = st.text_area(
            "Motivation",
            value="I want to improve education access for underserved learners through structured program execution.",
            height=90,
        )

    if st.button("Run AI Screening", type="primary", key="ai_single"):
        with st.spinner("🤖 Evaluating with OpenAI..."):
            app = Application(
                name=name,
                email=email,
                role_applied=role,
                skills=skills,
                experience=experience,
                motivation=motivation,
                availability=availability,
            )
            result = evaluate_application_with_ai(app)
            email_draft = generate_followup_email(name, role, result)

            k1, k2, k3 = st.columns(3)
            k1.metric("Final Score", result.final_score)
            k2.metric("Priority", result.priority)
            k3.metric("Action", result.recommended_action)

            st.markdown("### Structured Output (AI-Generated)")
            st.code(json.dumps(result.__dict__, indent=2), language="json")

            st.markdown("### Follow-up Email Draft")
            st.text_area("Email", value=email_draft, height=180)

with tab2:
    st.subheader("Process Multiple Applications (AI Scoring)")
    uploaded = st.file_uploader("Upload input CSV", type=["csv"], key="batch_ai")

    st.markdown(
        "Required columns: name, email, role_applied, skills, experience, motivation, availability"
    )

    if uploaded is not None:
        with tempfile.TemporaryDirectory() as tmp:
            in_path = os.path.join(tmp, "input.csv")
            out_path = os.path.join(tmp, "output.csv")

            with open(in_path, "wb") as f:
                f.write(uploaded.getbuffer())

            with st.spinner("⏳ Processing applications with AI..."):
                count = process_applications_csv(in_path, out_path, use_ai=True)

            with open(out_path, "rb") as f:
                data = f.read()

            st.success(f"✅ Processed {count} application(s) with AI evaluation.")
            st.download_button(
                "Download Screening Output CSV",
                data=data,
                file_name="screening_output_ai.csv",
                mime="text/csv",
                type="primary",
            )


with tab3:
    st.subheader("Evaluate One Application (Local Scoring - No AI)")
    c1, c2 = st.columns(2)

    with c1:
        name_local = st.text_input("Name", value="Ananya Shah", key="local_name")
        email_local = st.text_input("Email", value="ananya@example.com", key="local_email")
        role_local = st.selectbox(
            "Role Applied",
            options=[
                "Program Management Intern",
                "Research Intern",
                "Operations Intern",
                "Communications Intern",
            ],
            index=0,
            key="local_role",
        )
        availability_local = st.text_input("Availability", value="20 hours/week for 6 months", key="local_avail")

    with c2:
        skills_local = st.text_area(
            "Skills",
            value="Excel, stakeholder communication, event coordination",
            height=90,
            key="local_skills",
        )
        experience_local = st.text_area(
            "Experience",
            value="Led college community project with 120 students",
            height=90,
            key="local_exp",
        )
        motivation_local = st.text_area(
            "Motivation",
            value="I want to improve education access for underserved learners through structured program execution.",
            height=90,
            key="local_motiv",
        )

    if st.button("Run Local Screening", type="primary", key="local_screen"):
        app = Application(
            name=name_local,
            email=email_local,
            role_applied=role_local,
            skills=skills_local,
            experience=experience_local,
            motivation=motivation_local,
            availability=availability_local,
        )
        result = evaluate_application(app)
        email_draft = generate_followup_email(name_local, role_local, result)

        k1, k2, k3 = st.columns(3)
        k1.metric("Final Score", result.final_score)
        k2.metric("Priority", result.priority)
        k3.metric("Action", result.recommended_action)

        st.markdown("### Structured Output (Heuristic-Based)")
        st.code(json.dumps(result.__dict__, indent=2), language="json")

        st.markdown("### Follow-up Email Draft")
        st.text_area("Email", value=email_draft, height=180, key="local_email_out")

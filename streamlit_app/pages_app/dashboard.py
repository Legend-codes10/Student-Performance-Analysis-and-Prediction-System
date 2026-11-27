import streamlit as st
import pandas as pd
import api


def show():
    st.title("📊 Dashboard")

    try:
        summary = api.get_summary()
        top     = api.get_top_students(5)
    except Exception as e:
        st.error(f"⚠️ Cannot reach the backend. Is FastAPI running on port 8000?\n\n`{e}`")
        return

    # ── KPI row ────────────────────────────────────────────────────────────────
    pass_rate = (
        round(summary["passing_grades"] / summary["total_grades"] * 100, 1)
        if summary["total_grades"] > 0 else 0
    )

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Students",  summary["total_students"])
    c2.metric("Total Grades",    summary["total_grades"])
    c3.metric("Average Score",   f"{summary['average_score']}%")
    c4.metric("Pass Rate",       f"{pass_rate}%")
    c5.metric("Failing Grades",  summary["failing_grades"])

    st.markdown("---")

    # ── Top students table ─────────────────────────────────────────────────────
    st.subheader("🏆 Top 5 Students")
    if not top:
        st.info("No grade data yet. Add students and grades to see the leaderboard.")
    else:
        df = pd.DataFrame(top)[["name", "course", "average_score", "total_grades"]]
        df.index = range(1, len(df) + 1)
        df.columns = ["Name", "Course", "Avg Score (%)", "Grades"]

        def colour_score(val):
            if val >= 70:   return "color: #22c55e; font-weight:600"
            elif val >= 50: return "color: #f59e0b; font-weight:600"
            else:           return "color: #ef4444; font-weight:600"

        st.dataframe(
            df.style.applymap(colour_score, subset=["Avg Score (%)"]),
            use_container_width=True,
        )

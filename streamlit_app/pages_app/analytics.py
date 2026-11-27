import streamlit as st
import pandas as pd
import altair as alt
import api


def show():
    st.title("📈 Analytics")

    try:
        summary  = api.get_summary()
        top      = api.get_top_students(10)
        subjects = api.get_subject_averages()
    except Exception as e:
        st.error(f"Backend error: {e}")
        return

    # ── KPI row ────────────────────────────────────────────────────────────────
    pass_rate = (
        round(summary["passing_grades"] / summary["total_grades"] * 100, 1)
        if summary["total_grades"] > 0 else 0
    )
    fail_rate = round(100 - pass_rate, 1) if summary["total_grades"] > 0 else 0

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Students",      summary["total_students"])
    c2.metric("Total Grades",  summary["total_grades"])
    c3.metric("Avg Score",     f"{summary['average_score']}%")
    c4.metric("Pass Rate",     f"{pass_rate}%",  delta=f"{summary['passing_grades']} passing")
    c5.metric("Fail Rate",     f"{fail_rate}%",  delta=f"-{summary['failing_grades']} failing",
              delta_color="inverse")

    st.markdown("---")

    col_left, col_right = st.columns(2)

    # ── Subject averages bar chart ─────────────────────────────────────────────
    with col_left:
        st.subheader("📚 Average Score by Subject")
        if not subjects:
            st.info("No grade data yet.")
        else:
            df_sub = pd.DataFrame(subjects).rename(columns={"subject": "Subject",
                                                              "average": "Average (%)",
                                                              "count":   "# Grades"})
            chart = (
                alt.Chart(df_sub)
                .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, color="#6366f1")
                .encode(
                    x=alt.X("Subject:N", sort="-y", title=None),
                    y=alt.Y("Average (%):Q", scale=alt.Scale(domain=[0, 100]), title="Avg Score (%)"),
                    tooltip=["Subject", "Average (%)", "# Grades"],
                )
                .properties(height=280)
                .configure_axis(labelColor="#94a3b8", titleColor="#94a3b8", gridColor="#334155")
                .configure_view(strokeWidth=0)
                .configure(background="transparent")
            )
            st.altair_chart(chart, use_container_width=True)
            st.dataframe(df_sub.set_index("Subject"), use_container_width=True)

    # ── Pass / Fail donut ──────────────────────────────────────────────────────
    with col_right:
        st.subheader("✅ Pass / Fail Breakdown")
        if summary["total_grades"] == 0:
            st.info("No grade data yet.")
        else:
            pie_df = pd.DataFrame([
                {"Status": "Passing", "Count": summary["passing_grades"]},
                {"Status": "Failing", "Count": summary["failing_grades"]},
            ])
            pie = (
                alt.Chart(pie_df)
                .mark_arc(innerRadius=55, outerRadius=100)
                .encode(
                    theta=alt.Theta("Count:Q"),
                    color=alt.Color(
                        "Status:N",
                        scale=alt.Scale(domain=["Passing", "Failing"],
                                        range=["#22c55e", "#ef4444"]),
                        legend=alt.Legend(labelColor="#94a3b8", titleColor="#94a3b8"),
                    ),
                    tooltip=["Status", "Count"],
                )
                .properties(height=280)
                .configure_view(strokeWidth=0)
                .configure(background="transparent")
            )
            st.altair_chart(pie, use_container_width=True)

            # summary numbers
            pc1, pc2 = st.columns(2)
            pc1.metric("Passing", summary["passing_grades"], delta=f"{pass_rate}%")
            pc2.metric("Failing", summary["failing_grades"], delta=f"-{fail_rate}%", delta_color="inverse")

    st.markdown("---")

    # ── Top students bar chart + table ─────────────────────────────────────────
    st.subheader("🏆 Top 10 Students by Average Score")
    if not top:
        st.info("No grade data yet.")
    else:
        df_top = pd.DataFrame(top)

        bar = (
            alt.Chart(df_top)
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X("name:N", sort="-y", title=None),
                y=alt.Y("average_score:Q", scale=alt.Scale(domain=[0, 100]), title="Avg Score (%)"),
                color=alt.Color("average_score:Q",
                                scale=alt.Scale(scheme="purplebluegreen"),
                                legend=None),
                tooltip=["name", "course", "average_score", "total_grades"],
            )
            .properties(height=300)
            .configure_axis(labelColor="#94a3b8", titleColor="#94a3b8",
                            gridColor="#334155", labelAngle=-30)
            .configure_view(strokeWidth=0)
            .configure(background="transparent")
        )
        st.altair_chart(bar, use_container_width=True)

        # Ranked table
        df_table = df_top[["name", "course", "average_score", "total_grades"]].copy()
        df_table.index = range(1, len(df_table) + 1)
        df_table.columns = ["Name", "Course", "Avg Score (%)", "Total Grades"]

        def score_style(val):
            if val >= 70:   return "color:#22c55e;font-weight:700"
            elif val >= 50: return "color:#f59e0b;font-weight:700"
            return "color:#ef4444;font-weight:700"

        st.dataframe(
            df_table.style.applymap(score_style, subset=["Avg Score (%)"]),
            use_container_width=True,
        )

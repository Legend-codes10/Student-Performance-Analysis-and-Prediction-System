import streamlit as st
import pandas as pd
import api

SEMESTERS = [f"Semester {i}" for i in range(1, 7)]


def show():
    st.title("📝 Grades")

    try:
        students = api.get_students()
        all_grades = api.get_grades()
    except Exception as e:
        st.error(f"Backend error: {e}")
        return

    id_to_name = {s["id"]: s["name"] for s in students}

    tab_list, tab_add, tab_delete = st.tabs(["📋 All Grades", "➕ Add Grade", "🗑️ Delete Grade"])

    # ═══════════════════════════════ LIST ════════════════════════════════════
    with tab_list:
        if not all_grades:
            st.info("No grades yet. Use the **Add Grade** tab.")
        else:
            # Filter by student
            filter_opts = {"All Students": None}
            filter_opts.update({s["name"]: s["id"] for s in students})
            chosen = st.selectbox("Filter by student", list(filter_opts.keys()))
            sid_filter = filter_opts[chosen]

            grades = api.get_grades(sid_filter) if sid_filter else all_grades
            if not grades:
                st.info("No grades for this student.")
            else:
                rows = [{
                    "ID":        g["id"],
                    "Student":   id_to_name.get(g["student_id"], f"#{g['student_id']}"),
                    "Subject":   g["subject"],
                    "Score (%)": g["score"],
                    "Grade":     g["grade_letter"],
                    "Semester":  g["semester"],
                } for g in grades]

                df = pd.DataFrame(rows)

                def grade_color(val):
                    if val in ("A+", "A"):  return "color:#22c55e;font-weight:700"
                    if val in ("B", "C"):   return "color:#60a5fa;font-weight:700"
                    if val == "D":          return "color:#f59e0b;font-weight:700"
                    return "color:#ef4444;font-weight:700"

                st.dataframe(
                    df.style.applymap(grade_color, subset=["Grade"]),
                    use_container_width=True, hide_index=True,
                )
                st.caption(f"Showing {len(grades)} grade(s)")

    # ═══════════════════════════════ ADD ═════════════════════════════════════
    with tab_add:
        if not students:
            st.warning("Add students first before adding grades.")
        else:
            with st.form("add_grade_form", clear_on_submit=True):
                st.subheader("New Grade")
                c1, c2 = st.columns(2)
                student_names = {s["name"]: s["id"] for s in students}
                chosen_name = c1.selectbox("Student *", list(student_names.keys()))
                subject     = c2.text_input("Subject *", placeholder="Mathematics")

                c3, c4 = st.columns(2)
                score   = c3.number_input("Score (0–100) *", 0.0, 100.0, step=0.5)
                sem     = c4.selectbox("Semester *", SEMESTERS)

                if st.form_submit_button("➕ Add Grade", type="primary"):
                    if not subject:
                        st.warning("Subject is required.")
                    else:
                        try:
                            api.create_grade({
                                "student_id": student_names[chosen_name],
                                "subject":    subject,
                                "score":      score,
                                "semester":   sem,
                            })
                            st.success(f"Grade added for **{chosen_name}**!"); st.rerun()
                        except Exception as ex:
                            detail = getattr(ex.response, "json", lambda: {})().get("detail", str(ex)) \
                                     if hasattr(ex, "response") else str(ex)
                            st.error(f"Error: {detail}")

    # ═══════════════════════════════ DELETE ══════════════════════════════════
    with tab_delete:
        if not all_grades:
            st.info("No grades to delete.")
        else:
            grade_opts = {
                f"ID {g['id']} | {id_to_name.get(g['student_id'], '?')} | {g['subject']} | {g['score']}% ({g['grade_letter']}) | {g['semester']}": g["id"]
                for g in all_grades
            }
            chosen_label = st.selectbox("Select grade to delete", list(grade_opts.keys()))
            gid = grade_opts[chosen_label]
            if st.button("🗑️ Delete this Grade", type="primary"):
                try:
                    api.delete_grade(gid)
                    st.success("Grade deleted."); st.rerun()
                except Exception as ex:
                    st.error(f"Error: {ex}")

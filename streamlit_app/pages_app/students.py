import streamlit as st
import pandas as pd
import api

GENDERS   = ["Male", "Female", "Other"]
SEMESTERS = [f"Semester {i}" for i in range(1, 7)]


def _grade_badge(letter):
    colors = {
        "A+": "#22c55e", "A": "#22c55e",
        "B": "#60a5fa",  "C": "#60a5fa",
        "D": "#f59e0b",  "F": "#ef4444",
    }
    return colors.get(letter, "#94a3b8")


def show():
    st.title("🎓 Students")

    try:
        students = api.get_students()
    except Exception as e:
        st.error(f"Backend error: {e}")
        return

    # ── Tabs: List | Add | Edit ──────────────────────────────────────────────
    tab_list, tab_add, tab_edit = st.tabs(["📋 All Students", "➕ Add Student", "✏️ Edit / Delete"])

    # ═══════════════════════════════ LIST ════════════════════════════════════
    with tab_list:
        if not students:
            st.info("No students yet. Use the **Add Student** tab.")
        else:
            rows = []
            for s in students:
                rows.append({
                    "ID": s["id"],
                    "Name": s["name"],
                    "Email": s["email"],
                    "Age": s["age"],
                    "Gender": s["gender"],
                    "Course": s["course"],
                    "Grades": len(s.get("grades", [])),
                })
            df = pd.DataFrame(rows)
            st.dataframe(df, use_container_width=True, hide_index=True)

            st.markdown("---")
            # Student drill-down
            st.subheader("🔍 Student Detail")
            names = {s["id"]: s["name"] for s in students}
            chosen_id = st.selectbox("Select a student", list(names.keys()),
                                     format_func=lambda i: f"{names[i]} (ID {i})")
            if chosen_id:
                s = api.get_student(chosen_id)
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown(f"**Name:** {s['name']}")
                    st.markdown(f"**Email:** {s['email']}")
                    st.markdown(f"**Course:** {s['course']}")
                with col2:
                    st.markdown(f"**Age:** {s['age']}")
                    st.markdown(f"**Gender:** {s['gender']}")
                    grades = s.get("grades", [])
                    avg = round(sum(g["score"] for g in grades) / len(grades), 1) if grades else "N/A"
                    st.markdown(f"**Average Score:** {avg}{'%' if avg != 'N/A' else ''}")

                if grades:
                    st.markdown("**Grades:**")
                    gdf = pd.DataFrame(grades)[["subject", "score", "grade_letter", "semester"]]
                    gdf.columns = ["Subject", "Score (%)", "Grade", "Semester"]
                    st.dataframe(gdf, use_container_width=True, hide_index=True)
                else:
                    st.info("No grades for this student yet.")

                # ── Add grade inline ───────────────────────────────────────
                with st.expander("➕ Add a Grade for this Student"):
                    with st.form(f"inline_grade_{chosen_id}"):
                        c1, c2, c3 = st.columns(3)
                        subj = c1.text_input("Subject", placeholder="Mathematics")
                        sc   = c2.number_input("Score", 0.0, 100.0, step=0.5)
                        sem  = c3.selectbox("Semester", SEMESTERS)
                        if st.form_submit_button("Save Grade"):
                            try:
                                api.create_grade({"student_id": chosen_id, "subject": subj, "score": sc, "semester": sem})
                                st.success("Grade added!"); st.rerun()
                            except Exception as ex:
                                st.error(f"Error: {ex}")

    # ═══════════════════════════════ ADD ═════════════════════════════════════
    with tab_add:
        with st.form("add_student_form", clear_on_submit=True):
            st.subheader("New Student")
            c1, c2 = st.columns(2)
            name   = c1.text_input("Full Name *", placeholder="Jane Doe")
            email  = c2.text_input("Email *",     placeholder="jane@example.com")
            c3, c4, c5 = st.columns(3)
            age    = c3.number_input("Age *", 5, 100, value=20)
            gender = c4.selectbox("Gender *", GENDERS)
            course = c5.text_input("Course *", placeholder="Computer Science")

            submitted = st.form_submit_button("➕ Add Student", type="primary")
            if submitted:
                if not name or not email or not course:
                    st.warning("Please fill in all required fields.")
                else:
                    try:
                        api.create_student({"name": name, "email": email, "age": age,
                                            "gender": gender, "course": course})
                        st.success(f"Student **{name}** added successfully! 🎉")
                        st.rerun()
                    except Exception as ex:
                        detail = getattr(ex.response, "json", lambda: {})().get("detail", str(ex)) \
                                 if hasattr(ex, "response") else str(ex)
                        st.error(f"Error: {detail}")

    # ═══════════════════════════════ EDIT / DELETE ════════════════════════════
    with tab_edit:
        if not students:
            st.info("No students to edit.")
        else:
            names   = {s["id"]: s["name"] for s in students}
            edit_id = st.selectbox("Choose student to edit/delete",
                                   list(names.keys()),
                                   format_func=lambda i: f"{names[i]} (ID {i})",
                                   key="edit_sel")
            s = next(x for x in students if x["id"] == edit_id)

            with st.form("edit_student_form"):
                st.subheader(f"Edit — {s['name']}")
                c1, c2 = st.columns(2)
                name   = c1.text_input("Full Name",  value=s["name"])
                email  = c2.text_input("Email",      value=s["email"])
                c3, c4, c5 = st.columns(3)
                age    = c3.number_input("Age", 5, 100, value=s["age"])
                gender = c4.selectbox("Gender", GENDERS, index=GENDERS.index(s["gender"]) if s["gender"] in GENDERS else 0)
                course = c5.text_input("Course", value=s["course"])
                save   = st.form_submit_button("💾 Save Changes", type="primary")
                if save:
                    try:
                        api.update_student(edit_id, {"name": name, "email": email,
                                                      "age": age, "gender": gender, "course": course})
                        st.success("Updated!"); st.rerun()
                    except Exception as ex:
                        st.error(f"Error: {ex}")

            st.markdown("---")
            st.markdown("**⚠️ Danger Zone**")
            if st.button(f"🗑️ Delete {s['name']} (and all grades)", type="primary"):
                try:
                    api.delete_student(edit_id)
                    st.success("Student deleted."); st.rerun()
                except Exception as ex:
                    st.error(f"Error: {ex}")

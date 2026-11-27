import streamlit as st

st.set_page_config(
    page_title="Student Performance",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS ──────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* sidebar width */
[data-testid="stSidebar"] { min-width: 230px; max-width: 230px; }

/* metric cards */
[data-testid="stMetric"] {
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 10px;
    padding: 14px 18px;
}
[data-testid="stMetricLabel"] { color: #94a3b8 !important; font-size: .82rem !important; }
[data-testid="stMetricValue"] { color: #818cf8 !important; font-size: 1.9rem !important; }
[data-testid="stMetricDelta"] { color: #22c55e !important; }

/* dataframe header */
[data-testid="stDataFrame"] thead th { background:#1e293b; color:#94a3b8; }

/* form submit button */
div[data-testid="stForm"] button[kind="primaryFormSubmit"] {
    background: #6366f1; color: #fff; border-radius: 7px;
}

/* remove top padding */
.block-container { padding-top: 1.4rem !important; }
</style>
""", unsafe_allow_html=True)

# ── Sidebar navigation ──────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🎓 Student Performance")
    st.markdown("---")
    page = st.radio(
        "Navigate",
        ["📊 Dashboard", "🎓 Students", "📝 Grades", "📈 Analytics"],
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.caption("FastAPI backend: http://localhost:8000")

# ── Route to page ───────────────────────────────────────────────────────────────
if page == "📊 Dashboard":
    from pages_app.dashboard import show
    show()
elif page == "🎓 Students":
    from pages_app.students import show
    show()
elif page == "📝 Grades":
    from pages_app.grades import show
    show()
elif page == "📈 Analytics":
    from pages_app.analytics import show
    show()

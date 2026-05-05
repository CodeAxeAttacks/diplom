import streamlit as st
import pandas as pd
import ast

from make_dataset import make_dataset
from extract_skills import extract_skills
from project_classifier import SkillProjectClassifier
from make_report import generate_employee_recommendation_report


# =========================
# PAGE CONFIG
# =========================

st.set_page_config(
    page_title="HR Project Recommendation",
    layout="wide"
)


# =========================
# CSS
# =========================

st.markdown("""
<style>
.stApp {
    background: #fbf7ff;
    color: #2f2a3d;
}

h1, h2, h3, p, div, span {
    color: #2f2a3d;
}

.header-card {
    background: linear-gradient(90deg, #efe4ff, #fff6dc);
    padding: 28px 32px;
    border-radius: 28px;
    box-shadow: 0 6px 20px rgba(120, 80, 160, 0.12);
    margin-bottom: 24px;
}

.big-title {
    font-size: 32px;
    font-weight: 900;
    color: #4a3f63;
}

.subtitle {
    font-size: 16px;
    color: #6f647c;
    margin-top: 8px;
}

.summary-card {
    background: #fff6dc;
    color: #2f2a3d;
    padding: 30px 34px;
    border-radius: 28px;
    box-shadow: 0 6px 20px rgba(120, 80, 160, 0.12);
    font-size: 20px;
    line-height: 1.65;
    margin-bottom: 34px;
}

.card-title {
    font-size: 20px;
    font-weight: 900;
    margin-bottom: 14px;
    color: #7c5c2e;
}

.rec-card {
    background: #eaf7f0;
    color: #24382f;
    border-left: 9px solid #b794f4;
    padding: 28px 32px;
    border-radius: 28px;
    box-shadow: 0 6px 18px rgba(120, 80, 160, 0.12);
    margin-bottom: 22px;
}

.rec-title {
    font-size: 32px;
    font-weight: 900;
    color: #263445;
}

.rec-reason {
    font-size: 18px;
    line-height: 1.6;
    color: #344054;
    margin-top: 16px;
}

.confidence {
    background: #d9f8e6;
    color: #14532d;
    padding: 12px 20px;
    border-radius: 18px;
    font-weight: 900;
    font-size: 24px;
}

.factor {
    display: inline-block;
    background: #f1e8ff;
    color: #4b3869;
    padding: 10px 15px;
    margin: 6px;
    border-radius: 16px;
    font-size: 15px;
    font-weight: 700;
}

.skill {
    display: inline-block;
    background: #e6f0ff;
    color: #244a7c;
    padding: 9px 14px;
    margin: 5px;
    border-radius: 15px;
    font-size: 15px;
    font-weight: 700;
}

.task-card {
    background: #f3f8ff;
    padding: 24px;
    border-radius: 24px;
    color: #2f2a3d;
}

div[data-testid="metric-container"] label {
    font-size: 1rem !important;
}

div[data-testid="metric-container"] [data-testid="stMetricValue"] {
    font-size: 1.55rem !important;
}

div[data-testid="stTextInput"] input {
    background: #fff8ef !important;
    border: none !important;
    color: #3a304a !important;
    box-shadow: none !important;
    font-size: 1.35rem !important;
    outline: none !important;
}

div[data-testid="stTextInput"] label {
    color: #5a4a72 !important;
    font-weight: 700 !important;
    font-size: 1.3rem !important;
}

div.stButton > button {
    background: #e8dbff !important;
    color: #3d2f58 !important;
    border: 1px solid #d6c4f5 !important;
    font-size: 1.45rem !important;
    font-weight: 700 !important;
}

div.stButton > button:hover {
    background: #decdfc !important;
    color: #33264d !important;
    border: 1px solid #cab2ef !important;
}
</style>
""", unsafe_allow_html=True)


# =========================
# HELPERS
# =========================

def parse_skills(x):
    if isinstance(x, list):
        return x
    if isinstance(x, str):
        try:
            parsed = ast.literal_eval(x)
            if isinstance(parsed, list):
                return parsed
        except Exception:
            return []
    return []


def safe_int(value):
    try:
        if pd.isna(value):
            return "—"
        return int(round(float(value)))
    except Exception:
        return "—"


def safe_float(value, ndigits=2):
    try:
        if pd.isna(value):
            return "—"
        return round(float(value), ndigits)
    except Exception:
        return "—"


@st.cache_resource
def load_classifier():
    clf = SkillProjectClassifier()
    clf.load("project_model.pkl")
    return clf


@st.cache_data
def load_data():
    
    df = pd.read_csv("emp_and_skills.csv")

    return df


# =========================
# LOAD DATA
# =========================

with st.spinner("Загружаем данные и модель..."):
    emp_skill = load_data()
    classifier = load_classifier()


top_n = st.sidebar.slider(
    "Количество рекомендаций",
    min_value=1,
    max_value=5,
    value=3
)

# =========================
# BASE PROFILE
# =========================

header_left, header_right = st.columns([5, 2], vertical_alignment="center")

with header_left:
    st.markdown("""
    <div class="header-card">
        <div class="big-title">HR-рекомендация проектной команды</div>
        <div class="subtitle">
            Автоматический портрет сотрудника на основе задач Jira, компетенций и модели рекомендаций
        </div>
    </div>
    """, unsafe_allow_html=True)

with header_right:
    employee_idx_input = st.text_input(
        "Индекс сотрудника",
        value="0"
    )
    try:
        employee_idx = int(employee_idx_input)
    except Exception:
        employee_idx = 0
    employee_idx = max(0, min(employee_idx, len(emp_skill) - 1))

    generate_btn = st.button(
        "Сгенерировать портрет",
        type="primary",
        use_container_width=True
    )

employee_row = emp_skill.iloc[employee_idx]

st.markdown(f"""
<div class="header-card">
    <div class="big-title">Профиль сотрудника</div>
    <div class="subtitle">
        ID: {employee_row.get("employee_id", "—")} · 
        текущий проект: {employee_row.get("project_name_txt", "—")} · 
        грейд: {employee_row.get("grade_code", "—")}
    </div>
</div>
""", unsafe_allow_html=True)

age = safe_int(employee_row.get("age"))
wrk_days = safe_int(employee_row.get("wrk_days"))
activity = safe_int(employee_row.get("activity_count"))
score_360 = safe_float(employee_row.get("score_360"), 2)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Возраст", age)
col2.metric("Стаж, дней", wrk_days)
col3.metric("Активность Jira", activity)
col4.metric("Оценка 360", score_360)


# =========================
# GENERATE REPORT
# =========================

if generate_btn:
    with st.spinner("Генерируем портрет сотрудника..."):
        report = generate_employee_recommendation_report(
            employee_row=employee_row,
            classifier=classifier,
            top_n=top_n
        )

    # =========================
    # SUMMARY
    # =========================

    st.markdown(f"""
    <div class="summary-card">
        <div class="card-title" style="font-size:22px;">Краткое описание сотрудника</div>
        {report.get("employee_summary", "Описание не сгенерировано")}
    </div>
    """, unsafe_allow_html=True)


    # =========================
    # RECOMMENDATIONS
    # =========================

    st.markdown("## Рекомендованные команды")

    for rec in report.get("recommended_teams", []):
        project_group = rec.get("project_group", "—")
        confidence = rec.get("confidence", "—")
        reason = rec.get("reason") or rec.get("reasons") or "Причина не указана"

        st.markdown(f"""
        <div class="rec-card">
            <div style="display:flex; justify-content:space-between; align-items:center; gap:20px;">
                <div class="rec-title">{project_group}</div>
                <div class="confidence">{confidence}</div>
            </div>
            <div class="rec-reason">{reason}</div>
        </div>
        """, unsafe_allow_html=True)


    # =========================
    # PROFILE FACTORS
    # =========================

    st.markdown("## Факторы профиля")

    factors = report.get("profile_factors", {})

    factor_html = ""
    for k, v in factors.items():
        if k == "skills":
            continue
        factor_html += f'<span class="factor"><b>{k}</b>: {v}</span>'

    st.markdown(f"""
    <div class="summary-card" style="background:#f4edff;">
        <div class="card-title" style="color:#5d3f8c;">Факторы</div>
        {factor_html}
    </div>
    """, unsafe_allow_html=True)


    # =========================
    # SKILLS
    # =========================

    st.markdown("## Навыки сотрудника")

    skills = factors.get("skills", employee_row.get("skills", []))
    skills = parse_skills(skills)

    skill_html = "".join([
        f'<span class="skill">{skill}</span>'
        for skill in skills
    ])

    st.markdown(f"""
    <div class="summary-card" style="background:#eef6ff;">
        <div class="card-title" style="color:#34506f;">Skills</div>
        {skill_html}
    </div>
    """, unsafe_allow_html=True)


    # =========================
    # TASKS
    # =========================

    with st.expander("Посмотреть задачи сотрудника"):
        st.markdown(f"""
        <div class="task-card">
            {employee_row.get("all_tasks", "")}
        </div>
        """, unsafe_allow_html=True)

else:
    st.info("Выбери индекс сотрудника сверху справа и нажми «Сгенерировать портрет».")

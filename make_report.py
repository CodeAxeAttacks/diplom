import json
import re
import pandas as pd
from openai import OpenAI
from corp_slang import GRADE_DESCRIPTION
from project_classifier import SkillProjectClassifier

classifier = SkillProjectClassifier()
classifier.load("project_model.pkl")

MODEL_NAME = "llama3.2"

client = OpenAI(
    base_url="http://127.0.0.1:11434/v1",
    api_key="ollama"
)


def safe_json_loads(text: str):
    if not text:
        return {}
    
    json_match = re.search(r"\{.*\}", text, re.DOTALL)
    json_str = json_match.group(0) if json_match else text.strip()
    
    try:
        return json.loads(json_str)
    except json.JSONDecodeError:
        print("⚠️ Warning: Не удалось распарсить JSON от модели")
        return {}


def get_experience_text(wrk_days):
    try:
        years = float(wrk_days) / 365
    except (TypeError, ValueError):
        return "стаж в компании не определён"
    
    if years < 0.5:
        return f"работает в компании около {int(float(wrk_days))} дней"
    elif years < 2:
        return f"работает в компании около {years:.1f} года"
    else:
        return f"работает в компании около {years:.1f} лет"


def get_activity_text(activity_count):
    try:
        activity = float(activity_count)
    except (TypeError, ValueError):
        return "уровень активности по Jira не определён"
    
    if activity < 50:
        return "низкая активность по задачам Jira"
    elif activity < 300:
        return "средняя активность по задачам Jira"
    elif activity < 800:
        return "высокая активность по задачам Jira"
    else:
        return "очень высокая активность по задачам Jira"


def get_sex_text(sex_id):
    if sex_id == 1:
        return "мужчина"
    elif sex_id == 2:
        return "женщина"
    else:
        return "пол не указан"


def generate_employee_recommendation_report(employee_row, classifier, top_n=3):
    # ==================== Подготовка данных ====================
    skills = employee_row.get("skills", [])
    tasks = str(employee_row.get("all_tasks", ""))[:7000]
    
    prediction = classifier.predict(skills)
    model_recommendations = prediction["top_classes"][:top_n]

    grade = str(employee_row.get("grade_code", "unknown"))
    grade_desc = GRADE_DESCRIPTION.get(grade, "грейд не определён")

    experience_text = get_experience_text(employee_row.get("wrk_days"))
    activity_text = get_activity_text(employee_row.get("activity_count"))
    sex_text = get_sex_text(employee_row.get("sex_id"))
    age = employee_row.get("age")
    age = int(age) if pd.notna(age) else None

    model_recommendations_text = "\n".join([
        f"- {group}: {round(prob * 100, 1)}%" 
        for group, prob in model_recommendations
    ])

    # ==================== Промпт ====================
    prompt = f"""
Ты — HR-аналитик в финтех-компании.
Твоя задача:
1. Кратко описать профиль сотрудника с учётом демографии и навыков.
2. Для каждой рекомендуемой проектной группы указать:
   - ключевые навыки, важные для группы;
   - краткую причину, почему сотрудник подходит в эту группу.

ВАЖНО:
- Используй ТОЛЬКО группы из "Рекомендации модели".
- Учитывай пол, возраст и должность при формировании summary.
- Skills обязательно учти.
- Заполни necessary_skills и reasons для каждой команды.

Верни строго JSON:

{{
  "employee_summary": "краткое описание сотрудника и его деятельности около пяти предложений",
  "profile_factors": {{
    "grade": "...",
    "experience": "...",
    "activity": "...",
    "demographics": "...",
    "score_360": "...",
    "current_project": "..."
  }},
  "necessary_skills": {{
    "НазваниеГруппы1": "ключевые навыки, важные для группы, через запятую, без лишних пояснений",
    "НазваниеГруппы2": "..."
  }},
  "reasons": {{
    "НазваниеГруппы1": "1–2 предложения, почему сотрудник подходит в эту группу",
    "НазваниеГруппы2": "..."
  }}
}}

Данные сотрудника:
- grade_code: {grade} — {grade_desc}
- стаж: {experience_text}
- пол: {sex_text}
- возраст: {age if age else 'не указан'}
- activity: {activity_text} (count = {employee_row.get('activity_count')})
- score_360: {employee_row.get('score_360')}
- текущий проект: {employee_row.get('project_name_txt', 'не указан')}

Skills сотрудника: {skills}

Рекомендации модели:
{model_recommendations_text}

Задачи сотрудника:
{tasks}
"""

    # ==================== Запрос к LLM ====================
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1,
        max_tokens=900
    )

    llm_result = safe_json_loads(response.choices[0].message.content)

    # ==================== Формирование финального отчёта ====================
    necessary_skills_dict = llm_result.get("reasons", {})

    recommended_teams = []
    for group, prob in model_recommendations:
        recommended_teams.append({
            "project_group": group,
            "confidence": f"{round(prob * 100, 1)}%",
            "reasons": necessary_skills_dict.get(
                group
            )
        })

    # Демография
    def format_age(age: int) -> str:
        last_digit = age % 10
        last_two = age % 100

        if 10 <= last_two <= 20:
            return "лет"
        if last_digit == 1:
            return "год"
        if last_digit in (2, 3, 4):
            return "года"
        return "лет"

    if age is not None:
        age_unit = format_age(age)
        demographics = f"мужчина, {age} {age_unit}"
    else:
        demographics = "мужчина, возраст не указан"

    final_report = {
        "employee_summary": llm_result.get("employee_summary", "Описание не сгенерировано"),
        "profile_factors": {
            "grade": f"{grade} — {grade_desc}",
            "experience": experience_text,
            "activity": activity_text,
            "demographics": demographics,
            "score_360": employee_row.get("score_360"),
            "skills": skills
        },
        "recommended_teams": recommended_teams
    }

    return final_report

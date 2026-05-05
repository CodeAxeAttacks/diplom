import warnings
warnings.filterwarnings("ignore")

import pandas as pd
from collections import Counter
from typing import List
import ast
from corp_slang import PROJECT_GROUP


GLOBAL_NOISE_SKILLS = {
    "development",
    "bugfix",
    "testing",
    "documentation",
    "security",
    "cards",
    "integration",
    "сервис",
    "клиент",
    "банк",
    "мтс"
}

NORMALIZE_MAP = {
    "платёж": "payments",
    "платеж": "payments",
    "payment": "payments",
    "перевод": "payments",
    "переводы": "payments",
    "сбп": "sbp",
    "sbp": "sbp",
    "карта": "cards",
    "карты": "cards",
    "карт": "cards",
    "кредит": "lending",
    "кредиты": "lending",
    "витрина": "data_mart",
    "витрины": "data_mart",
    "dwh mart": "data_mart",
    "ехд": "dwh",
    "отчет": "reporting",
    "отчёт": "reporting",
    "дашборд": "analytics",
    "сайт": "website",
    "страница": "website",
    "страницы": "website",
    "макет": "design",
    "дизайн": "design",
    "баннер": "design",
    "смс": "sms",
    "пуш": "push",
    "кешбэк": "loyalty",
    "премиум": "premium",
    "эквайринг": "acquiring",
    "андроид": "android"
}


def parse_skills(x):
    if isinstance(x, list):
        return x
    if isinstance(x, str):
        try:
            parsed = ast.literal_eval(x)
            if isinstance(parsed, list):
                return parsed
        except Exception:
            pass
    return []


def normalize_skill(skill: str) -> str:
    if not isinstance(skill, str):
        return ""
    s = skill.strip().lower()
    # Если в нормализующем мапе, берем оттуда
    if s in NORMALIZE_MAP:
        return NORMALIZE_MAP[s]
    # Если это уже английское слово, оставляем его как есть
    if s.isascii() and s.isalpha():
        return s
    # Иначе — просто нормализованная строка
    return s


def extract_specification(
    skills_df: pd.DataFrame,
    project_col: str = "project_name_txt",
    skills_col: str = "skills",
    top_n: int = 50
) -> pd.DataFrame:
    df = skills_df.copy()
    df[skills_col] = df[skills_col].apply(parse_skills)
    df[skills_col] = df[skills_col].apply(lambda xs: [normalize_skill(x) for x in xs])
    df[skills_col] = df[skills_col].apply(
        lambda xs: [x for x in xs if x and x not in GLOBAL_NOISE_SKILLS]
    )
    df["project_group"] = df[project_col].map(PROJECT_GROUP)
    df = df[df["project_group"].notna()].copy()
    df = df[df[skills_col].apply(len) > 0].copy()

    rows = []
    for group_name, group_df in df.groupby("project_group"):
        all_skills: List[str] = []
        for skills in group_df[skills_col]:
            all_skills.extend(skills)
        counter = Counter(all_skills)
        rows.append({
            "project_group": group_name,
            "project_skills": [s for s, _ in counter.most_common(top_n)],
            "project_skill_weights": dict(counter.most_common(top_n)),
            "records_count": len(group_df)
        })

    return pd.DataFrame(rows)

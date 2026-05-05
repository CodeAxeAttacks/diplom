import re
import pandas as pd


def clean_text(text: str) -> str:
    if not isinstance(text, str) or not text.strip():
        return ""
    text = text.lower()
    text = re.sub(r'[\[\]\(\)]', ' ', text)
    text = re.sub(r'[^a-zа-я0-9\s.-]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def make_dataset(nrows: int | None = None, input_path: str = 'data/employee_dataset_new.csv'):
    employees = pd.read_csv(input_path)
    employees = employees.drop(columns=["Unnamed: 0"], errors="ignore")
    employees["non_na_count"] = employees.count(axis=1)
    employees = employees.loc[employees.groupby("employee_id")["non_na_count"].idxmax()]
    employees = employees.drop(columns="non_na_count")
    employees = employees[employees["hire_date"].notna()]

    top_projects = (
        employees.groupby("project_name_txt")
        .size()
        .sort_values(ascending=False)
        .head(60)
        .index
    )
    employees = employees[employees["project_name_txt"].isin(top_projects)]
    employees["score_360"] = employees["score_360"].fillna(employees["score_360"].median())
    employees["grade_code"] = employees["grade_code"].fillna("unknown")
    employees["is_fintech_flg"] = employees["is_fintech_flg"].fillna(0)
    employees["all_tasks"] = employees["all_tasks"].apply(clean_text)

    if nrows is None:
        return employees.copy()
    return employees.head(nrows).copy()

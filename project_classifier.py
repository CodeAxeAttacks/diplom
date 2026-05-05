import ast
import numpy as np
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, top_k_accuracy_score
from sklearn.utils.class_weight import compute_class_weight
from corp_slang import PROJECT_GROUP

GLOBAL_NOISE_SKILLS = {
    "development", "bugfix", "testing", "documentation", "security",
    "cards", "integration", "сервис", "клиент", "банк", "мтс"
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


def clean_employee_skills(skills):
    skills = parse_skills(skills)
    cleaned = []
    for s in skills:
        s = str(s).strip().lower()
        if not s or len(s) <= 2:
            continue
        if s in GLOBAL_NOISE_SKILLS:
            continue
        cleaned.append(s)
    return list(dict.fromkeys(cleaned))


class SkillProjectClassifier:
    def __init__(self, random_state=42, max_iter=3000):
        self.random_state = random_state
        self.max_iter = max_iter
        self.mlb = MultiLabelBinarizer()
        self.clf = None
        self.classes_ = None
        self.skill_to_idx = None

    def prepare_data(self, df, project_group_col="project_group"):
        df = df.copy()

        df["skills"] = df["skills"].apply(clean_employee_skills)
        df = df[df["skills"].apply(len) > 0].copy()

        if project_group_col not in df.columns:
            if "project_name_txt" not in df.columns:
                raise ValueError(
                    "Нет project_group и нет project_name_txt, из которого можно сделать project_group"
                )
            df[project_group_col] = df["project_name_txt"].map(PROJECT_GROUP)

        df = df[df[project_group_col].notna()].copy()

        print("Распределение классов:")
        print(df[project_group_col].value_counts())

        return df

    def train(self, df, project_group_col="project_group", test_size=0.25):
        """Обучение модели"""
        df = self.prepare_data(df, project_group_col)
        
        train_df, test_df = train_test_split(
            df,
            test_size=test_size,
            random_state=self.random_state,
            stratify=df[project_group_col],
            shuffle=True
        )

        # Vectorization
        self.mlb.fit(train_df["skills"])
        self.skill_to_idx = {skill: i for i, skill in enumerate(self.mlb.classes_)}

        X_train = self.mlb.transform(train_df["skills"])
        X_test = self.mlb.transform(test_df["skills"])
        
        y_train = train_df[project_group_col]
        y_test = test_df[project_group_col]

        # Logistic Regression
        self.clf = LogisticRegression(
            max_iter=self.max_iter,
            class_weight="balanced",
            solver="liblinear",
            random_state=self.random_state,
            multi_class="auto"
        )
        
        self.clf.fit(X_train, y_train)
        self.classes_ = self.clf.classes_

        # Оценка
        self.evaluate(X_test, y_test)
        
        return self

    def evaluate(self, X_test, y_test):
        """Оценка качества"""
        proba = self.clf.predict_proba(X_test)
        pred = self.clf.predict(X_test)

        print("\n" + "="*50)
        print("LOGISTIC REGRESSION")
        print("="*50)
        print(f"Accuracy: {accuracy_score(y_test, pred):.4f}")
        print(f"Top-1:    {top_k_accuracy_score(y_test, proba, k=1, labels=self.classes_):.4f}")
        print(f"Top-3:    {top_k_accuracy_score(y_test, proba, k=3, labels=self.classes_):.4f}")
        print(f"Top-5:    {top_k_accuracy_score(y_test, proba, k=5, labels=self.classes_):.4f}")
        print("\nClassification Report:")
        print(classification_report(y_test, pred))

    def predict(self, skills):
        """Предсказание для одного сотрудника или списка сотрудников"""

        # один сотрудник: строка вида "['skill1', 'skill2']"
        if isinstance(skills, str):
            skills_list = [parse_skills(skills)]

        # один сотрудник: обычный list skills
        elif isinstance(skills, list) and (len(skills) == 0 or isinstance(skills[0], str)):
            skills_list = [skills]

        # несколько сотрудников: list of lists
        elif isinstance(skills, list) and isinstance(skills[0], list):
            skills_list = skills

        else:
            skills_list = [[]]

        X = self.mlb.transform([clean_employee_skills(s) for s in skills_list])
        proba = self.clf.predict_proba(X)

        results = []
        for p in proba:
            sorted_idx = np.argsort(p)[::-1]
            results.append({
                "predicted_class": self.classes_[np.argmax(p)],
                "top_classes": [
                    (self.classes_[i], round(float(p[i]), 4))
                    for i in sorted_idx[:5]
                ]
            })

        return results[0] if len(results) == 1 else results


    def predict_proba(self, skills):
        """Вернуть вероятности для одного сотрудника или списка сотрудников"""

        if isinstance(skills, str):
            skills_list = [parse_skills(skills)]

        elif isinstance(skills, list) and (len(skills) == 0 or isinstance(skills[0], str)):
            skills_list = [skills]

        elif isinstance(skills, list) and isinstance(skills[0], list):
            skills_list = skills

        else:
            skills_list = [[]]

        X = self.mlb.transform([clean_employee_skills(s) for s in skills_list])
        return self.clf.predict_proba(X)
    
    def save(self, path="model.pkl"):
        joblib.dump({
            "clf": self.clf,
            "mlb": self.mlb,
            "classes": self.classes_
        }, path)

    def load(self, path="model.pkl"):
        data = joblib.load(path)
        self.clf = data["clf"]
        self.mlb = data["mlb"]
        self.classes_ = data["classes"]
        return self

    
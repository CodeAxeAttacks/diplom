# extract_skills.py

import warnings
warnings.filterwarnings("ignore")

import inspect
from collections import namedtuple

ArgSpec = namedtuple("ArgSpec", "args varargs keywords defaults")

if not hasattr(inspect, "getargspec"):
    def getargspec(func):
        spec = inspect.getfullargspec(func)
        return ArgSpec(
            args=spec.args,
            varargs=spec.varargs,
            keywords=spec.varkw,
            defaults=spec.defaults
        )

    inspect.getargspec = getargspec

import re
import pandas as pd
from tqdm import tqdm
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
from gliner import GLiNER
import pymorphy2

from corp_slang import TASK_LEXICON
tqdm.pandas()

# =========================
# 0. ЛЕММАТИЗАЦИЯ
# =========================

morph = pymorphy2.MorphAnalyzer()

def lemmatize_word(word: str) -> str:
    try:
        return morph.parse(word)[0].normal_form
    except:
        return word

def normalize_skills(skills):
    result = []
    for s in skills:
        if " " not in s:  # только одиночные слова
            s = lemmatize_word(s)
        result.append(s)
    return list(dict.fromkeys(result))

# =========================
# 1. ФИЛЬТР МУСОРА
# =========================

BAD_WORDS = {
    "что", "для", "от", "до", "при", "после",
    "новой", "новый", "новые",
    "система", "данные", "данных",
    "проект", "задача", "под", "без", "тот", "нет",
    "не"
}

def clean_final_skills(skills):
    return [
        s for s in skills
        if len(s) > 2 and (" " in s or s not in BAD_WORDS)
    ]

# =========================
# 2. TF-IDF
# =========================

def extract_tfidf_skills(df: pd.DataFrame):
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 3),
        min_df=3,
        max_df=0.7,
        max_features=4000,
        sublinear_tf=True
    )

    X = vectorizer.fit_transform(df["all_tasks"])
    terms = vectorizer.get_feature_names_out()

    def get_top_terms(vec, top_n=20):
        row = vec.toarray().ravel()
        idx = row.argsort()[::-1][:top_n]
        return [terms[i] for i in idx if row[i] > 0]

    return [get_top_terms(X[i]) for i in range(X.shape[0])]

# =========================
# 3. GLiNER
# =========================

gliner_model = GLiNER.from_pretrained("urchade/gliner_medium-v2.1")

GLINER_LABELS = [
    "technology",
    "system",
    "tool",
    "product",
    "domain",
]

def extract_gliner(text):
    try:
        entities = gliner_model.predict_entities(
            text[:5000],
            GLINER_LABELS,
            threshold=0.45
        )
        return list(set([e["text"].lower() for e in entities]))
    except:
        return []

# =========================
# 4. Mapping
# =========================

def map_skills(text):
    result = set()
    for k, v in TASK_LEXICON.items():
        if k in text:
            result.add(v)
    return list(result)

# =========================
# 5. MAIN
# =========================

def extract_skills(df: pd.DataFrame) -> pd.DataFrame:
    
    df = df.copy()

    tfidf_skills = extract_tfidf_skills(df)
    gliner_skills = df["all_tasks"].progress_apply(extract_gliner)
    mapped_skills = df["all_tasks"].apply(map_skills)

    def combine(i):
        all_skills = (
            tfidf_skills[i] +
            gliner_skills.iloc[i] +
            mapped_skills.iloc[i]
        )

        # 1. нормализация форм слов
        skills = normalize_skills(all_skills)

        # 2. чистка мусора
        skills = clean_final_skills(skills)

        # 3. подсчёт важности уже после нормализации
        counter = Counter(skills)

        # 4. топ компетенций
        skills = [s for s, _ in counter.most_common(30)]

        return skills

    df["skills"] = [combine(i) for i in range(len(df))]

    return df

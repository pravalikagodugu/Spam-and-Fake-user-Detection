import os
import json
import joblib
import pandas as pd
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC

# Direct import assuming preprocess.py and model_utils.py are in the same folder
from .preprocess import TextCleaner
from .model_utils import SPAM_MODEL_PATH, SPAM_VEC_PATH, SPAM_META_PATH

# Data path
DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'spamdatasets.xlsx')

def _load_data():
    df = pd.read_excel(DATA_PATH)
    text_col, label_col = None, None
    for c in df.columns:
        lc = c.lower()
        if lc in ['message','text','tweet','content','sms','formatted_content']:  # added your column
            text_col = c
        if lc in ['label','spam','is_spam','target','class']:
            label_col = c
    if text_col is None or label_col is None:
        raise ValueError('Expected text and label columns in spamdatasets.xlsx')
    return df[text_col].astype(str), df[label_col].astype(int)

def train_best_spam_model():
    X, y = _load_data()
    candidates = [
        ('LogisticRegression', LogisticRegression(max_iter=1000)),
        ('MultinomialNB', MultinomialNB()),
        ('LinearSVC', LinearSVC())
    ]
    best_name, best_score, best_pipeline = None, -1, None

    for name, clf in candidates:
        pipe = Pipeline([
            ('clean', TextCleaner()),
            ('tfidf', TfidfVectorizer(ngram_range=(1,2), min_df=2)),
            ('clf', clf)
        ])
        score = cross_val_score(pipe, X, y, cv=5, scoring='accuracy').mean()
        print(f"{name} CV Accuracy: {score:.4f}")
        if score > best_score:
            best_name, best_score, best_pipeline = name, score, pipe

    # Fit on all data and save
    best_pipeline.fit(X, y)
    tfidf = best_pipeline.named_steps['tfidf']
    clf = best_pipeline.named_steps['clf']

    os.makedirs(os.path.dirname(SPAM_MODEL_PATH), exist_ok=True)  # create models folder if missing
    joblib.dump(clf, SPAM_MODEL_PATH)
    joblib.dump(tfidf, SPAM_VEC_PATH)
    with open(SPAM_META_PATH, 'w') as f:
        json.dump({'model': best_name, 'accuracy': float(best_score)}, f)

    print(f"\nSaved model to {SPAM_MODEL_PATH}")
    print(f"Saved vectorizer to {SPAM_VEC_PATH}")
    print(f"Saved metadata to {SPAM_META_PATH}")
    return best_name, float(best_score)

if __name__ == "__main__":
    name, acc = train_best_spam_model()
    print(f"\nTrained {name} with accuracy {acc:.4f}")

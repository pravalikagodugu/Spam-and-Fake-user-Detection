import os, json, joblib, pandas as pd, numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import SVC
from .model_utils import FAKE_MODEL_PATH, FAKE_SCALER_PATH, FAKE_META_PATH, expected_fake_features

DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'train.xlsx')

def _load_data():
    df = pd.read_excel(DATA_PATH)
    # Try to infer target column
    target_col = None
    for c in df.columns:
        if c.lower() in ['label','target','is_fake','fake']:
            target_col = c
            break
    if target_col is None:
        raise ValueError('Expected a target column like label/target/is_fake/fake in train.xlsx')
    # Ensure feature columns exist or try to infer common Twitter metrics
    for c in expected_fake_features:
        if c not in df.columns:
            df[c] = 0
    X = df[expected_fake_features].fillna(0)
    y = df[target_col].astype(int)
    return X, y

def train_best_fake_model():
    X, y = _load_data()
    scaler = StandardScaler()
    Xs = scaler.fit_transform(X)

    candidates = [
        ('LogisticRegression', LogisticRegression(max_iter=1000)),
        ('RandomForest', RandomForestClassifier(n_estimators=300)),
        ('GradientBoosting', GradientBoostingClassifier()),
        ('SVC', SVC(kernel='rbf', probability=True))
    ]
    best_name, best_score, best_model = None, -1, None
    for name, clf in candidates:
        score = cross_val_score(clf, Xs, y, cv=5, scoring='accuracy').mean()
        if score > best_score:
            best_name, best_score, best_model = name, score, clf
    # Fit on all data and persist
    best_model.fit(Xs, y)
    joblib.dump(best_model, FAKE_MODEL_PATH)
    joblib.dump(scaler, FAKE_SCALER_PATH)
    with open(FAKE_META_PATH, 'w') as f:
        json.dump({'model': best_name, 'accuracy': float(best_score), 'features': expected_fake_features}, f)
    return best_name, float(best_score)

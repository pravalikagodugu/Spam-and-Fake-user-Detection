import os, joblib, json
from sklearn.feature_extraction.text import TfidfVectorizer

MODEL_DIR = os.path.join(os.path.dirname(__file__), 'models')
os.makedirs(MODEL_DIR, exist_ok=True)

SPAM_MODEL_PATH = os.path.join(MODEL_DIR, 'spam_model.pkl')
SPAM_VEC_PATH = os.path.join(MODEL_DIR, 'spam_vectorizer.pkl')
SPAM_META_PATH = os.path.join(MODEL_DIR, 'spam_meta.json')

FAKE_MODEL_PATH = os.path.join(MODEL_DIR, 'fake_model.pkl')
FAKE_SCALER_PATH = os.path.join(MODEL_DIR, 'fake_scaler.pkl')
FAKE_META_PATH = os.path.join(MODEL_DIR, 'fake_meta.json')

# Define features we expect for fake-user detection (adjust to your dataset)
expected_fake_features = [
    'followers_count','friends_count','statuses_count','favourites_count',
    'verified','listed_count','account_age_days'
]

def ensure_models():
    # placeholder: in real deployment you might train on startup if files missing
    return os.path.exists(SPAM_MODEL_PATH) and os.path.exists(FAKE_MODEL_PATH)

def load_spam_model():
    model = joblib.load(SPAM_MODEL_PATH)
    vectorizer = joblib.load(SPAM_VEC_PATH)
    meta = json.load(open(SPAM_META_PATH)) if os.path.exists(SPAM_META_PATH) else {'model':'unknown','accuracy':0}
    return model, vectorizer, meta.get('model','unknown'), meta.get('accuracy',0)

def load_fake_model():
    model = joblib.load(FAKE_MODEL_PATH)
    scaler = joblib.load(FAKE_SCALER_PATH)
    meta = json.load(open(FAKE_META_PATH)) if os.path.exists(FAKE_META_PATH) else {'model':'unknown','accuracy':0}
    return model, scaler, meta.get('model','unknown'), meta.get('accuracy',0)

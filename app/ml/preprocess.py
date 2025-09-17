import re
from sklearn.base import BaseEstimator, TransformerMixin

class TextCleaner(BaseEstimator, TransformerMixin):
    def fit(self, X, y=None):
        return self
    def transform(self, X):
        return [self._clean_text(t) for t in X]
    def _clean_text(self, t):
        t = t.lower()
        t = re.sub(r'http\S+|www\S+', ' ', t)
        t = re.sub(r'[^a-z0-9\s]', ' ', t)
        t = re.sub(r'\s+', ' ', t).strip()
        return t

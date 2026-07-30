import numpy as np

# MAP@3 Metric from https://www.kaggle.com/code/sulaniishara/smart-fertilizer-ranker-map-3-xgboost?scriptVersionId=245255380&cellId=86
"""def mapk(actual, predicted, k=3):
    def apk(a, p, k):
        if len(p) > k:
            p = p[:k]
        score = 0.0
        num_hits = 0.0
        for i, pred in enumerate(p):
            if pred == a and pred not in p[:i]:
                num_hits += 1.0
                score += num_hits / (i + 1.0)
        return score
    return np.mean([apk(a, p, k) for a, p in zip(actual, predicted)])"""

# Claude
def mapk(y_true, y_proba, k: int = 3) -> float:
    y_true = np.asarray(y_true).ravel()
    y_proba = np.asarray(y_proba)
    
    assert y_proba.ndim == 2, f"y_proba muss 2D sein, ist aber {y_proba.shape}"
    assert y_proba.shape[0] == y_true.shape[0], "n_samples stimmt nicht überein"
    
    top_k = np.argsort(-y_proba, axis=1)[:, :k]
    match = (top_k == y_true.reshape(-1, 1))
    hit = match.any(axis=1)
    rank = np.argmax(match, axis=1)
    scores = np.where(hit, 1.0 / (rank + 1), 0.0)
    return scores.mean()

def mapk_sklearn(y_true, y_proba, k=3):
    return mapk(np.asarray(y_true), y_proba, k=k)
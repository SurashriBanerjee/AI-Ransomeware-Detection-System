import os
import joblib
import numpy as np
from sklearn.ensemble import IsolationForest

# Save/load model in the same folder as this file
MODEL_PATH = os.path.join(os.path.dirname(__file__), "iforest_model.pkl")


# ---------------------------------------------------------
# 1) Feature extraction (THIS FIXES YOUR IMPORT ERROR)
# ---------------------------------------------------------
EVENT_MAP = {
    "MODIFY": 1,
    "RENAME": 2,
    "ENCRYPT": 3,
}

def extract_features(activity_or_dict):
    """
    Convert a FileActivity model instance OR a dict payload into a 2D numpy array
    shaped (1, n_features) that the IsolationForest can consume.

    Features used:
      - event_score (MODIFY/RENAME/ENCRYPT -> 1/2/3, unknown -> 0)
      - filename_length
      - process_length
    """
    # Support both Django model instance and dict
    if isinstance(activity_or_dict, dict):
        event = (activity_or_dict.get("event") or "").upper()
        filename = activity_or_dict.get("filename") or ""
        process = activity_or_dict.get("process") or ""
    else:
        event = (getattr(activity_or_dict, "event", "") or "").upper()
        filename = getattr(activity_or_dict, "filename", "") or ""
        process = getattr(activity_or_dict, "process", "") or ""

    event_score = EVENT_MAP.get(event, 0)
    filename_length = len(filename)
    process_length = len(process)

    return np.array([[event_score, filename_length, process_length]], dtype=float)


# ---------------------------------------------------------
# 2) Train model
# ---------------------------------------------------------
def train_iforest(X, n_estimators=100, contamination=0.05):
    """
    Train an Isolation Forest model on data X (2D array) and save it.
    """
    model = IsolationForest(
        n_estimators=n_estimators,
        max_samples="auto",
        contamination=contamination,
        random_state=42
    )
    model.fit(X)
    joblib.dump(model, MODEL_PATH)
    return model


# ---------------------------------------------------------
# 3) Load model
# ---------------------------------------------------------
def load_model():
    """Load trained model if exists."""
    if os.path.exists(MODEL_PATH):
        try:
            return joblib.load(MODEL_PATH)
        except Exception:
            return None
    return None


# ---------------------------------------------------------
# 4) Score / Predict
# ---------------------------------------------------------
def score_iforest(model, X):
    """
    Returns anomaly scores using decision_function:
      higher score => more normal
      lower score  => more anomalous
    """
    if model is None:
        return None
    return model.decision_function(X)


def is_anomaly(model, X):
    """
    Returns True if IsolationForest predicts anomaly (-1), else False.
    """
    if model is None:
        return False
    pred = model.predict(X)  # -1 anomaly, 1 normal
    return bool(pred[0] == -1)

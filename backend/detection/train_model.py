import numpy as np
import joblib
from sklearn.ensemble import IsolationForest
from detection.models import FileActivity


# Convert DB logs into numeric features
def load_training_data():
    activities = FileActivity.objects.all()

    data = []

    for activity in activities:
        event_score = 0

        if activity.event.upper() == "MODIFY":
            event_score = 1
        elif activity.event.upper() == "RENAME":
            event_score = 2
        elif activity.event.upper() == "ENCRYPT":
            event_score = 3

        filename_length = len(activity.filename)
        process_length = len(activity.process)

        data.append([
            event_score,
            filename_length,
            process_length
        ])

    return np.array(data)


def train_model():
    X = load_training_data()

    if len(X) == 0:
        print("No data available for training")
        return

    model = IsolationForest(
        n_estimators=100,
        contamination=0.05,
        random_state=42
    )

    model.fit(X)

    joblib.dump(model, "detection/iforest_model.pkl")

    print("Model trained and saved successfully!")
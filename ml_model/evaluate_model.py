
from pathlib import Path
import pandas as pd

from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report

base_dir = Path(__file__).resolve().parent

data = pd.read_csv(base_dir / "training_data.csv")
X = data.drop(columns=["Career"])
y = data["Career"]

# Keep a separate test set
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Create and train the model
model = LogisticRegression(
    max_iter=3000,
    class_weight="balanced"
)

model.fit(X_train, y_train)

# Test predictions on data not used for training
predictions = model.predict(X_test)

print("\n--- Independent Test Results ---")
print(
    "Test accuracy:",
    round(accuracy_score(y_test, predictions) * 100, 2),
    "%"
)

print("\n--- Performance for Each Career ---")
print(
    classification_report(
        y_test,
        predictions,
        zero_division=0
    )
)

# Cross-validation on the full dataset
cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

scores = cross_val_score(
    LogisticRegression(
        max_iter=3000,
        class_weight="balanced"
    ),
    X,
    y,
    cv=cv,
    scoring="accuracy"
)

print("\n--- Five-Fold Cross-Validation ---")
print("Fold scores:", (scores * 100).round(2))
print("Average accuracy:", round(scores.mean() * 100, 2), "%")

print("\nEvaluation completed.")
print("Existing career_model.pkl was not changed.")


from pathlib import Path

import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score


# Locate the ml_model folder automatically
base_dir = Path(__file__).resolve().parent

# Load the newly generated dataset
data = pd.read_csv(base_dir / "training_data.csv")

# Separate skills (input features) and career names (labels)
X = data.drop(columns=["Career"])
y = data["Career"]

print("Training data loaded successfully!")
print("Total examples:", len(data))
print("Total skill features:", len(X.columns))
print("Total careers:", y.nunique())

# Split data for training and testing
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

model = LogisticRegression(
    max_iter=3000,
    class_weight="balanced"
)

model.fit(X_train, y_train)

# Evaluate the model
y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)

print("\nModel training completed!")
print("Model accuracy:", round(accuracy * 100, 2), "%")

# Save the trained model
model_path = base_dir / "career_model.pkl"
joblib.dump(model, model_path)

print("Model saved successfully!")
print("Saved location:", model_path)

# Test the model with sample student skills
sample_skills = [
    "Python",
    "SQL",
    "Pandas",
    "Excel"
]

student_data = {
    skill: int(skill in sample_skills)
    for skill in X.columns
}

new_student = pd.DataFrame([student_data], columns=X.columns)

prediction = model.predict(new_student)

print("\nSample student skills:", sample_skills)
print("Recommended career:", prediction[0])

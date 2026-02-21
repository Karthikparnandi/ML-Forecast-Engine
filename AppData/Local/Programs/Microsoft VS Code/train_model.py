"""
Disease Forecasting ML Model Training Script
Trains a RandomForest classifier for disease outbreak prediction
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import joblib
import os

print("=" * 60)
print("Disease Forecasting Model Training Pipeline")
print("=" * 60)

# Step 1: Generate synthetic dataset
print("\nStep 1: Generating synthetic epidemiological dataset...")
np.random.seed(42)

n_samples = 5000

# Generate features
population_density = np.random.uniform(500, 15000, n_samples)      # People per km²
avg_temperature = np.random.uniform(5, 40, n_samples)              # Celsius
humidity = np.random.uniform(20, 95, n_samples)                    # Percentage
prior_case_count = np.random.uniform(0, 500, n_samples)            # Count of cases

# Create feature matrix
X = pd.DataFrame({
    'population_density': population_density,
    'avg_temperature': avg_temperature,
    'humidity': humidity,
    'prior_case_count': prior_case_count
})

# Generate target variable (outbreak risk: 0 or 1)
# Logic: Higher density, moderate temperature, higher humidity, and more prior cases increase outbreak risk
y = (
    (population_density > 8000) &
    (avg_temperature > 15) &
    (avg_temperature < 30) &
    (humidity > 60) |
    (prior_case_count > 200)
).astype(int)

# Add some random noise for realism
noise_indices = np.random.choice(n_samples, size=int(0.1 * n_samples), replace=False)
y[noise_indices] = 1 - y[noise_indices]

print(f"[OK] Dataset Generated: {n_samples} samples, {X.shape[1]} features")
print(f"   Class Distribution: {np.bincount(y)}")
print()

# Step 2: Split data
print("Step 2: Splitting dataset into train/test sets...")
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"[OK] Training set: {len(X_train)} samples")
print(f"[OK] Test set: {len(X_test)} samples")
print()

# Step 3: Train model
print("Step 3: Training RandomForest Classifier...")
model = RandomForestClassifier(
    n_estimators=100,
    max_depth=15,
    min_samples_split=5,
    min_samples_leaf=2,
    random_state=42,
    n_jobs=-1
)
model.fit(X_train, y_train)
print("[OK] Model training completed!")
print()

# Step 4: Evaluate model
print("Step 4: Evaluating model performance...")
y_pred = model.predict(X_test)
y_pred_proba = model.predict_proba(X_test)

accuracy = accuracy_score(y_test, y_pred)
precision = precision_score(y_test, y_pred)
recall = recall_score(y_test, y_pred)
f1 = f1_score(y_test, y_pred)

print(f"   Accuracy:  {accuracy:.4f} ({accuracy*100:.2f}%)")
print(f"   Precision: {precision:.4f}")
print(f"   Recall:    {recall:.4f}")
print(f"   F1-Score:  {f1:.4f}")
print()

# Step 5: Feature importance
print("Step 5: Feature Importance Analysis...")
feature_importance = pd.DataFrame({
    'feature': X.columns,
    'importance': model.feature_importances_
}).sort_values('importance', ascending=False)

for idx, row in feature_importance.iterrows():
    print(f"   {row['feature']:.<25} {row['importance']:.4f}")
print()

# Step 6: Save model
print("Step 6: Saving trained model to disk...")
model_path = "model.pkl"
joblib.dump(model, model_path)
print(f"[OK] Model saved to: {model_path}")
print(f"   File size: {os.path.getsize(model_path) / 1024:.2f} KB")
print()

# Step 7: Model metadata
print("Step 7: Model Metadata")
print(f"   Algorithm: RandomForestClassifier")
print(f"   Features: {list(X.columns)}")
print(f"   Classes: [0 = No Outbreak Risk, 1 = Outbreak Risk]")
print(f"   Training samples: {len(X_train)}")
print(f"   Test samples: {len(X_test)}")
print()

print("=" * 60)
print("Model training pipeline completed successfully!")
print("=" * 60)

import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from joblib import dump

# 1️⃣ Load data
df = pd.read_csv('ml/segments_sample.csv')
X = df[['crime_rate','lighting','foot_traffic']]
y = df['label']

# 2️⃣ Split into train/test sets
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 3️⃣ Train Logistic Regression model
clf = LogisticRegression(max_iter=500)
clf.fit(X_train, y_train)

# 4️⃣ Check accuracy
print("Train Accuracy:", clf.score(X_train, y_train))
print("Test Accuracy:", clf.score(X_test, y_test))

# 5️⃣ Save model
dump(clf, 'ml/model.joblib')
print("Model saved as ml/model.joblib")

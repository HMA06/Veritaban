
import joblib
import pandas as pd
from sqlalchemy import create_engine
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

engine = create_engine(
    "postgresql+psycopg2://churn_user:churn_pass@localhost:5433/customerdb"
)

# 1. سحب البيانات من قاعدة البيانات باستعلام SQL
df = pd.read_sql("SELECT * FROM customers", engine)

# 2. تجهيز البيانات
y = df["churn"].astype(int)
X = df.drop(columns=["customer_id", "churn"])

# تعبئة القيم الفارغة في total_charges بالوسيط
X["total_charges"] = X["total_charges"].fillna(X["total_charges"].median())

# تحويل النصوص إلى أعمدة 0/1 (One-Hot Encoding)
X = pd.get_dummies(X, drop_first=True).astype(float)

# 3. تقسيم البيانات: 80% تدريب و20% اختبار
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 4. تدريب النموذج
model = RandomForestClassifier(
    n_estimators=200,
    random_state=42,
    class_weight="balanced",
)
model.fit(X_train, y_train)

# 5. التقييم على بيانات الاختبار
y_pred = model.predict(X_test)

accuracy = accuracy_score(y_test, y_pred)
precision = precision_score(y_test, y_pred)
recall = recall_score(y_test, y_pred)
f1 = f1_score(y_test, y_pred)

print("Accuracy :", round(accuracy, 4))
print("Precision:", round(precision, 4))
print("Recall   :", round(recall, 4))
print("F1-score :", round(f1, 4))

# 6. حفظ نتائج التقييم داخل قاعدة البيانات
with engine.begin() as conn:
    conn.exec_driver_sql(
        """
        INSERT INTO model_metrics
            (model_name, accuracy, precision_score, recall_score, f1_score)
        VALUES (%s, %s, %s, %s, %s)
        """,
        ("RandomForest", accuracy, precision, recall, f1),
    )

print("METRICS SAVED TO DATABASE")


# 7. حساب التوقعات لبيانات الاختبار وحفظها في جدول predictions
probabilities = model.predict_proba(X_test)[:, 1]
predicted = model.predict(X_test)
customer_ids = df.loc[X_test.index, "customer_id"]

predictions_df = pd.DataFrame({
    "customer_id": customer_ids.values,
    "churn_probability": [round(float(p), 4) for p in probabilities],
    "predicted_churn": [bool(c) for c in predicted],
    "model_name": "RandomForest",
})

with engine.begin() as conn:
    # نحذف التوقعات القديمة لنفس النموذج حتى ما تتكرر إذا أعدنا التشغيل
    conn.exec_driver_sql(
        "DELETE FROM predictions WHERE model_name = %s", ("RandomForest",)
    )

predictions_df.to_sql("predictions", engine, if_exists="append", index=False)

print("PREDICTIONS SAVED:", len(predictions_df))


# 8. حفظ النموذج والأعمدة التي تدرب عليها
import os
os.makedirs("models", exist_ok=True)
joblib.dump(
    {"model": model, "columns": list(X.columns)},
    "models/churn_model.joblib",
)
print("MODEL SAVED")
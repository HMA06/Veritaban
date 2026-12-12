import pandas as pd
from sqlalchemy import create_engine

engine = create_engine(
    "postgresql+psycopg2://churn_user:churn_pass@localhost:5433/customerdb"
)

df = pd.read_csv("data/raw/Telco-Customer-Churn.csv")

# تنظيف: الخانات الفارغة في TotalCharges تصير NULL
df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")

# تحويل Yes/No إلى True/False
yes_no_columns = ["Partner", "Dependents", "PhoneService", "PaperlessBilling", "Churn"]
for column in yes_no_columns:
    df[column] = df[column].map({"Yes": True, "No": False})

df["SeniorCitizen"] = df["SeniorCitizen"].map({1: True, 0: False})

# تطابق أسماء الأعمدة مع أسماء الجدول
df = df.rename(columns={
    "customerID": "customer_id",
    "SeniorCitizen": "senior_citizen",
    "Partner": "partner",
    "Dependents": "dependents",
    "PhoneService": "phone_service",
    "MultipleLines": "multiple_lines",
    "InternetService": "internet_service",
    "OnlineSecurity": "online_security",
    "OnlineBackup": "online_backup",
    "DeviceProtection": "device_protection",
    "TechSupport": "tech_support",
    "StreamingTV": "streaming_tv",
    "StreamingMovies": "streaming_movies",
    "Contract": "contract",
    "PaperlessBilling": "paperless_billing",
    "PaymentMethod": "payment_method",
    "MonthlyCharges": "monthly_charges",
    "TotalCharges": "total_charges",
    "Churn": "churn",
})

df.to_sql("customers", engine, if_exists="append", index=False)

print("ROWS IMPORTED:", len(df))
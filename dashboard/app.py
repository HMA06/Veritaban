import uuid

import joblib
import pandas as pd
import streamlit as st
from sqlalchemy import create_engine

st.set_page_config(page_title="Customer Churn Dashboard", layout="wide")
st.title("Customer Churn Prediction Dashboard")

engine = create_engine(
    "postgresql+psycopg2://churn_user:churn_pass@localhost:5433/customerdb"
)


# ---------- تحميل البيانات والنموذج ----------

@st.cache_data
def load_predictions():
    query = """
        SELECT c.customer_id, c.contract, c.tenure, c.monthly_charges,
               c.churn AS actual_churn,
               p.churn_probability, p.predicted_churn
        FROM predictions p
        JOIN customers c ON c.customer_id = p.customer_id
        WHERE p.model_name = 'RandomForest'
    """
    return pd.read_sql(query, engine)


@st.cache_resource
def load_model():
    return joblib.load("models/churn_model.joblib")


# ---------- الإحصائيات والرسوم ----------

df = load_predictions()

total = len(df)
predicted_leave = int(df["predicted_churn"].sum())
predicted_stay = total - predicted_leave
risk_rate = predicted_leave / total * 100

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total customers (test set)", total)
col2.metric("Predicted to leave", predicted_leave)
col3.metric("Predicted to stay", predicted_stay)
col4.metric("Churn risk", f"{risk_rate:.1f}%")

st.subheader("Churn probability distribution")
distribution = df["churn_probability"].round(1).value_counts().sort_index()
st.bar_chart(distribution)

st.subheader("Predicted churn rate by contract type (%)")
by_contract = df.groupby("contract")["predicted_churn"].mean() * 100
st.bar_chart(by_contract)

st.subheader("Customer predictions")
st.dataframe(
    df.sort_values("churn_probability", ascending=False),
    hide_index=True,
)


# ---------- توقع عميل جديد وحفظه ----------

st.subheader("Predict a new customer")

saved = load_model()
model = saved["model"]
columns = saved["columns"]

with st.form("new_customer"):
    tenure = st.number_input("Tenure (months)", min_value=0, max_value=100, value=4)
    monthly = st.number_input("Monthly charges", min_value=0.0, max_value=200.0, value=80.0)
    contract = st.selectbox("Contract", ["Month-to-month", "One year", "Two year"])
    internet = st.selectbox("Internet service", ["DSL", "Fiber optic", "No"])
    tech = st.selectbox("Tech support", ["Yes", "No", "No internet service"])
    payment = st.selectbox(
        "Payment method",
        ["Electronic check", "Mailed check", "Bank transfer (automatic)", "Credit card (automatic)"],
    )
    submitted = st.form_submit_button("Predict")

if submitted:
    customer = {
        "gender": "Female",
        "senior_citizen": False,
        "partner": False,
        "dependents": False,
        "tenure": tenure,
        "phone_service": True,
        "multiple_lines": "No",
        "internet_service": internet,
        "online_security": "No",
        "online_backup": "No",
        "device_protection": "No",
        "tech_support": tech,
        "streaming_tv": "No",
        "streaming_movies": "No",
        "contract": contract,
        "paperless_billing": True,
        "payment_method": payment,
        "monthly_charges": monthly,
        "total_charges": monthly * tenure,
    }

    # نفس التحويل اللي صار على بيانات التدريب (One-Hot)
    row = (
        pd.get_dummies(pd.DataFrame([customer]))
        .reindex(columns=columns, fill_value=0)
        .astype(float)
    )
    probability = model.predict_proba(row)[0][1]

    st.metric("Churn probability", f"{probability * 100:.1f}%")
    if probability >= 0.5:
        st.error("High churn risk")
    else:
        st.success("Low churn risk")

    # حفظ العميل الجديد في جدول customers
    new_id = "NEW-" + uuid.uuid4().hex[:8].upper()
    customer_row = pd.DataFrame([customer])
    customer_row.insert(0, "customer_id", new_id)
    customer_row["churn"] = None  # غير معروف لأنه عميل جديد
    customer_row.to_sql("customers", engine, if_exists="append", index=False)

    # حفظ التوقع في جدول predictions
    with engine.begin() as conn:
        conn.exec_driver_sql(
            """
            INSERT INTO predictions
                (customer_id, churn_probability, predicted_churn, model_name)
            VALUES (%s, %s, %s, %s)
            """,
            (new_id, round(float(probability), 4), bool(probability >= 0.5), "RandomForest"),
        )

    st.caption(f"Saved to database as {new_id}")
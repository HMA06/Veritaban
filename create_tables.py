from sqlalchemy import create_engine

engine = create_engine(
    "postgresql+psycopg2://churn_user:churn_pass@localhost:5433/customerdb"
)

SQL = """
CREATE TABLE IF NOT EXISTS customers (
    customer_id VARCHAR(20) PRIMARY KEY,
    gender VARCHAR(10) NOT NULL,
    senior_citizen BOOLEAN NOT NULL,
    partner BOOLEAN NOT NULL,
    dependents BOOLEAN NOT NULL,
    tenure INTEGER NOT NULL,
    phone_service BOOLEAN NOT NULL,
    multiple_lines VARCHAR(30) NOT NULL,
    internet_service VARCHAR(20) NOT NULL,
    online_security VARCHAR(30) NOT NULL,
    online_backup VARCHAR(30) NOT NULL,
    device_protection VARCHAR(30) NOT NULL,
    tech_support VARCHAR(30) NOT NULL,
    streaming_tv VARCHAR(30) NOT NULL,
    streaming_movies VARCHAR(30) NOT NULL,
    contract VARCHAR(20) NOT NULL,
    paperless_billing BOOLEAN NOT NULL,
    payment_method VARCHAR(40) NOT NULL,
    monthly_charges NUMERIC(10,2) NOT NULL,
    total_charges NUMERIC(10,2),
    churn BOOLEAN
);

CREATE TABLE IF NOT EXISTS predictions (
    prediction_id SERIAL PRIMARY KEY,
    customer_id VARCHAR(20) NOT NULL REFERENCES customers(customer_id),
    churn_probability NUMERIC(5,4) NOT NULL,
    predicted_churn BOOLEAN NOT NULL,
    model_name VARCHAR(50) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_predictions_customer
    ON predictions(customer_id);

CREATE TABLE IF NOT EXISTS model_metrics (
    metric_id SERIAL PRIMARY KEY,
    model_name VARCHAR(50) NOT NULL,
    accuracy NUMERIC(6,4),
    precision_score NUMERIC(6,4),
    recall_score NUMERIC(6,4),
    f1_score NUMERIC(6,4),
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);
"""

with engine.begin() as conn:
    conn.exec_driver_sql(SQL)

print("TABLES CREATED")
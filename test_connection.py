from sqlalchemy import create_engine, text

engine = create_engine(
    "postgresql+psycopg2://churn_user:churn_pass@localhost:5433/customerdb"
)

with engine.connect() as conn:
    version = conn.execute(text("SELECT version();")).scalar()
    print("CONNECTED")
    print(version)
import time
from sqlalchemy import create_engine

engine = create_engine(
    "postgresql+psycopg2://churn_user:churn_pass@localhost:5433/customerdb"
)

QUERY = "SELECT * FROM bench_orders WHERE customer_id = 'C500000'"


def median_ms(runs=20):
    # نشغّل الاستعلام 20 مرة ونأخذ الوسيط عشان ما يتأثر بقفزة وحدة
    times = []
    with engine.connect() as conn:
        for _ in range(runs):
            start = time.perf_counter()
            conn.exec_driver_sql(QUERY).fetchall()
            times.append((time.perf_counter() - start) * 1000)
    times.sort()
    return round(times[len(times) // 2], 3)


# 1. جدول اختبار فيه مليون صف، بدون فهرس
with engine.begin() as conn:
    conn.exec_driver_sql("DROP TABLE IF EXISTS bench_orders")
    conn.exec_driver_sql("""
        CREATE TABLE bench_orders AS
        SELECT g AS order_id,
               'C' || g::text AS customer_id,
               random() * 100 AS amount
        FROM generate_series(1, 1000000) AS g
    """)

print("Without index (ms):", median_ms())

# 2. إضافة فهرس على customer_id
with engine.begin() as conn:
    conn.exec_driver_sql("CREATE INDEX idx_bench_customer ON bench_orders(customer_id)")
    conn.exec_driver_sql("ANALYZE bench_orders")

print("With index (ms):", median_ms())
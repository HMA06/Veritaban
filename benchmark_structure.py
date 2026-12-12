import time
from sqlalchemy import create_engine

engine = create_engine(
    "postgresql+psycopg2://churn_user:churn_pass@localhost:5433/customerdb"
)


def median_ms(sql, runs=20):
    times = []
    with engine.connect() as conn:
        for _ in range(runs):
            start = time.perf_counter()
            conn.exec_driver_sql(sql).fetchall()
            times.append((time.perf_counter() - start) * 1000)
    times.sort()
    return round(times[len(times) // 2], 3)


# 1. جدول JSON بنفس عدد الصفوف (مليون)
with engine.begin() as conn:
    conn.exec_driver_sql("DROP TABLE IF EXISTS bench_docs")
    conn.exec_driver_sql("""
        CREATE TABLE bench_docs AS
        SELECT g AS order_id,
               jsonb_build_object(
                   'order_id', g,
                   'customer_id', 'C' || g::text,
                   'amount', random() * 100
               ) AS data
        FROM generate_series(1, 1000000) AS g
    """)
    # فهرس على حقل داخل الـ JSON
    conn.exec_driver_sql(
        "CREATE INDEX idx_docs_customer ON bench_docs ((data->>'customer_id'))"
    )
    conn.exec_driver_sql("ANALYZE bench_docs")

# 2. التأكد من الفهرس على الجدول المرتبط (موجود من التمرين السابق)
with engine.begin() as conn:
    conn.exec_driver_sql("CREATE INDEX IF NOT EXISTS idx_bench_customer ON bench_orders(customer_id)")
    conn.exec_driver_sql("ANALYZE bench_orders")

# 3. قياس الأداء
print("Lookup - relational (ms):", median_ms("SELECT * FROM bench_orders WHERE customer_id = 'C500000'"))
print("Lookup - JSON (ms):      ", median_ms("SELECT data FROM bench_docs WHERE data->>'customer_id' = 'C500000'"))
print("Average - relational (ms):", median_ms("SELECT AVG(amount) FROM bench_orders"))
print("Average - JSON (ms):      ", median_ms("SELECT AVG((data->>'amount')::numeric) FROM bench_docs"))

# 4. حجم كل جدول على الدسك (مع الفهارس)
with engine.connect() as conn:
    sizes = conn.exec_driver_sql(
        "SELECT pg_size_pretty(pg_total_relation_size('bench_orders')), "
        "pg_size_pretty(pg_total_relation_size('bench_docs'))"
    ).fetchone()
print("Size - relational:", sizes[0])
print("Size - JSON:      ", sizes[1])
\# Müşteri Kaybı Tahmini: Veritabanı ve Makine Öğrenmesi Entegrasyonu



PostgreSQL veritabanı ile Random Forest modelini çift yönlü bir veri akışıyla birleştiren bir projedir. Veriler SQL ile okunur، tahminler ve metrikler yeniden veritabanına yazılır، ve sonuçlar Streamlit arayüzünde gösterilir.



Veri seti: IBM Telco Customer Churn (7.043 müşteri، 21 sütun).



\## Kurulum



1\. Sanal ortam: `python -m venv .venv` ثم `.venv\\Scripts\\activate`

2\. Kütüphaneler: `python -m pip install -r requirements.txt`

3\. Veritabanı: `docker compose up -d`

4\. Veri: `data\\raw\\Telco-Customer-Churn.csv` ملفه من مستودع IBM

5\. `python create\_tables.py`

6\. `python import\_data.py` (مرة وحدة فقط)

7\. `python train\_model.py`

8\. `streamlit run dashboard\\app.py`



\## Dosyalar



\- `docker-compose.yml`: PostgreSQL 16 (المنفذ 5433)

\- `create\_tables.py`: إنشاء الجداول

\- `import\_data.py`: استيراد CSV

\- `train\_model.py`: تدريب Random Forest وحفظ النتائج

\- `dashboard/app.py`: واجهة Streamlit

\- `benchmark\_index.py` و`benchmark\_structure.py`: قياسات الأداء


# Müşteri Kaybı Tahmini: Veritabanı ve Makine Öğrenmesi Entegrasyonu

Bu proje, PostgreSQL veritabanı ile Random Forest makine öğrenmesi modelini çift yönlü bir veri akışıyla birleştirir. Veriler SQL sorgularıyla veritabanından okunur, model tahminleri ve performans metrikleri yeniden veritabanına yazılır ve sonuçlar Streamlit arayüzünde gösterilir.

Veri seti: IBM Telco Customer Churn (7.043 müşteri, 21 sütun).

## Gereksinimler

- Docker Desktop (Docker 29.0.1 ve Compose v2.40.3 ile test edilmiştir)
- Python 3.13.2
- Git

## Kurulum (Windows Komut İstemi)

    git clone https://github.com/HMA06/Veritaban.git CustomerChurnProject
    cd CustomerChurnProject
    python -m venv .venv
    .venv\Scripts\activate
    python -m pip install -r requirements.txt
    docker compose up -d
    mkdir data\raw
    curl.exe -L "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv" -o "data\raw\Telco-Customer-Churn.csv"
    python create_tables.py
    python import_data.py
    python train_model.py
    streamlit run dashboard\app.py

Arayüz http://localhost:8501 adresinde açılır.

Not: import_data.py yalnızca bir kez çalıştırılmalıdır. Tekrar çalıştırılması customer_id çakışma hatasına neden olur.

## Dosyalar

| Dosya | Görevi |
|---|---|
| docker-compose.yml | PostgreSQL 16 konteynerini çalıştırır (yerel port 5433) |
| create_tables.py | customers, predictions ve model_metrics tablolarını oluşturur |
| import_data.py | CSV verisini customers tablosuna aktarır |
| train_model.py | SQL ile veri çeker, Random Forest eğitir, sonuçları veritabanına yazar |
| dashboard/app.py | Streamlit arayüzü: istatistikler, grafikler ve yeni müşteri tahmini |
| benchmark_index.py | İndeksin sorgu süresine etkisini ölçer |
| benchmark_structure.py | İlişkisel tablo ile JSONB yapısını karşılaştırır |

## Güvenlik Notu

Veritabanı bilgileri yalnızca yerel geliştirme için kodun içinde yazılmıştır. Gerçek bir ortamda bu bilgiler ortam değişkenlerinde tutulmalıdır.

## Lisans

Bu proje akademik ödev kapsamında hazırlanmıştır.

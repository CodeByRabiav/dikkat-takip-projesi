# Dikkat Takip Projesi

## Proje Hakkında
Bu proje Python, OpenCV ve MediaPipe kullanarak gerçek zamanlı yüz ve göz takibi yapar. Göz kırpma, göz durumu ve bakış yönü gibi dikkat ile ilgili verileri toplar, Flask tabanlı bir API'ye gönderir ve web dashboard üzerinden görselleştirir.

## Kurulum

1. Proje klasörüne gidin:
    ```bash
    cd C:\projeler\dikkat_takip
    ```

2. Sanal ortam oluşturun ve aktif edin:

    - Windows:
    ```bash
    python -m venv venv
    .\venv\Scripts\activate
    ```

3. Gerekli Python paketlerini yükleyin:

    ```bash
    pip install flask flask_sqlalchemy flask_cors opencv-python mediapipe requests pandas openpyxl reportlab
    ```

## Çalıştırma

1. API sunucusunu başlatmak için terminalde:

    ```bash
    python attention_api\app.py
    ```

2. Başka bir terminal açarak (aynı sanal ortam aktifken) ana Python programını çalıştırın:

    ```bash
    python main.py
    ```

3. Web tarayıcınızdan dashboard’a erişmek için:

    ```
    http://127.0.0.1:5000/dashboard
    ```

## Kullanım

- `main.py` dosyası kamera görüntüsünü kullanarak göz kırpma ve bakış yönü gibi dikkat verilerini analiz eder.
- Elde edilen veriler Flask API sunucusuna gönderilir ve SQLite veritabanında saklanır.
- Dashboard üzerinden bu veriler listelenir ve istenirse Excel veya PDF olarak indirilebilir.




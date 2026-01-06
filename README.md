# Evo Teknoloji - Plaka Tanıma Sistemi

Gerçek zamanlı Türk plaka tanıma sistemi. YOLOv8 ONNX ve EasyOCR ile çalışır.

## Özellikler

- 🎥 **Webcam ile Gerçek Zamanlı Tanıma**: Web kameranızı kullanarak plakaları anında tespit eder
- 🚗 **Türk Plaka Formatı**: Türkiye plaka formatlarını (34 ABC 1234) tanır
- 🤖 **YOLOv8 ONNX**: Hızlı ve doğru plaka tespiti için ONNX modeli
- 📝 **OCR Teknolojisi**: EasyOCR ile plaka karakterlerini okur
- 📊 **Modern Dashboard**: Evo Teknoloji temalı kullanıcı arayüzü
- 💾 **Veritabanı Kaydı**: Tespit edilen plakaları MongoDB'de saklar

## Sistem Gereksinimleri

- **Python**: 3.8 veya üzeri
- **Node.js**: 14 veya üzeri
- **Webcam**: USB veya dahili kamera
- **İşletim Sistemi**: Windows 10/11

## Kurulum ve Çalıştırma

### Otomatik Kurulum (Önerilen)

1. `setup.bat` dosyasına çift tıklayın
2. Kurulum otomatik olarak tamamlanacaktır
3. Tarayıcınızda http://localhost:3000 açılacaktır

### Manuel Kurulum

#### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

#### Frontend

```bash
cd frontend
yarn install
yarn start
```

## ONNX Model (Opsiyonel)

Sistem varsayılan olarak yedek tespit yöntemi ile çalışır. Daha iyi performans için:

1. YOLOv8 plaka tanıma ONNX modelini indirin
2. `backend/models/plate_detector.onnx` olarak kaydedin
3. Sistemi yeniden başlatın

### Model Kaynakları

- [RobFlow Universe - Turkish License Plate](https://universe.roboflow.com/)
- [Ultralytics YOLOv8](https://docs.ultralytics.com/)

## Kullanım

1. Tarayıcınızda http://localhost:3000 adresini açın
2. Kamera izinlerini onaylayın
3. Kameraya plaka gösterin
4. Sistem otomatik olarak plakayı tespit edip ekranda gösterecektir
5. Tespit edilen plakalar "Son Tespitler" bölümünde listelenir

## Teknolojiler

### Backend
- FastAPI
- YOLOv8 ONNX
- EasyOCR
- OpenCV
- MongoDB

### Frontend
- React
- Tailwind CSS
- Font Awesome
- Sortable.js

## API Endpoints

- `GET /api/video-feed`: Canlı kamera akışı
- `GET /api/detections`: Tespit edilen plakalar
- `POST /api/detections`: Yeni tespit kaydet
- `GET /api/stats`: İstatistikler

## Sorun Giderme

### Kamera Açılmıyor
- Kameranın başka bir uygulama tarafından kullanılmadığından emin olun
- Tarayıcı kamera izinlerini kontrol edin
- Sistem ayarlarından kamera erişimini kontrol edin

### OCR Çalışmıyor
- EasyOCR ilk çalıştırmada model dosyalarını indirir (1-2 dakika sürebilir)
- İnternet bağlantınızı kontrol edin

### ONNX Model Hatası
- Model dosyasının doğru dizinde olduğundan emin olun
- Sistem yedek tespit yöntemi ile çalışmaya devam edecektir

## Lisans

MIT License

## İletişim

Evo Teknoloji - Plaka Tanıma Sistemi

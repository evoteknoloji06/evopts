# Evo Teknoloji - Plaka Tanıma Sistemi
## Kurulum ve Kullanım Kılavuzu

---

## 📋 Gereksinimler

### Yazılım Gereksinimleri
- **Python 3.8+** - [İndir](https://www.python.org/downloads/)
- **Node.js 14+** - [İndir](https://nodejs.org/)
- **Git** (opsiyonel) - [İndir](https://git-scm.com/)

### Donanım Gereksinimleri
- **Webcam**: USB veya dahili kamera
- **RAM**: Minimum 4GB (8GB önerilen)
- **İşlemci**: Intel i5 veya üzeri
- **İşletim Sistemi**: Windows 10/11

---

## 🚀 Hızlı Başlangıç

### Adım 1: Projeyi İndirin

Zip dosyasını çıkarın veya Git kullanarak klonlayın:
```bash
git clone <repository-url>
cd plate-recognition-system
```

### Adım 2: Otomatik Kurulum

**En kolay yöntem** - Sadece BAT dosyasını çalıştırın:

1. `setup.bat` dosyasına **çift tıklayın**
2. Kurulum otomatik olarak tamamlanacak (5-10 dakika)
3. Tarayıcınızda otomatik olarak sistem açılacak

**Not**: İlk kurulumda Python kütüphaneleri indirilecek, bu biraz zaman alabilir.

---

## 🔧 Manuel Kurulum (İsteğe Bağlı)

Otomatik kurulum çalışmazsa manuel olarak yapabilirsiniz:

### Backend Kurulumu

```bash
cd backend

# Sanal ortam olustur
python -m venv venv

# Sanal ortami aktive et
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Kutuphaneleri yukle
pip install -r requirements.txt

# Servisi baslat
python -m uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

### Frontend Kurulumu

Yeni bir terminal açın:

```bash
cd frontend

# Kutuphaneleri yukle
yarn install

# Servisi baslat
yarn start
```

---

## 📹 Sistem Testi

### Kamera Erişim Testi

Kameranızın çalıştığından emin olmak için:

```bash
python test_camera.py
```

Bu test:
- ✓ Kamera erişimini kontrol eder
- ✓ Görüntü okuma yeteneğini test eder  
- ✓ Plaka tespit algoritmasını dener

### Sistem Kontrolü

1. Backend kontrolü:
   - Tarayıcıda `http://localhost:8001/api/` adresini açın
   - `{"message": "Plate Recognition System Active"}` görmeli siniz

2. Frontend kontrolü:
   - Tarayıcıda `http://localhost:3000` adresini açın
   - Dashboard görünmelidir

---

## 🎯 Kullanım

### Normal Kullanım

1. **Sistemi Başlatın**:
   - `setup.bat` dosyasını çalıştırın (ilk seferden sonra)
   - VEYA `RUN_LOCAL.bat` dosyasını kullanın

2. **Dashboard'a Erişin**:
   - Tarayıcınızda otomatik olarak açılacak
   - Manuel: http://localhost:3000

3. **Plaka Gösterin**:
   - Webcam'e bir plaka gösterin
   - Sistem otomatik olarak tespit edecek
   - Plaka numarası ekranda görünecek
   - "Son Tespitler" listesinde kaydedilecek

### Dashboard Özellikleri

- **📊 İstatistikler**: Toplam giriş, izinli araçlar, misafirler, yasaklı araçlar
- **📹 Canlı Kamera**: Gerçek zamanlı video akışı
- **📝 Son Tespitler**: Tespit edilen plakaların listesi
- **🔄 Kamera Düzenleme**: Kamera pozisyonlarını sürükle-bırak ile değiştirin

---

## 🛠️ ONNX Model Kurulumu (Opsiyonel - Daha İyi Performans)

Sistem varsayılan olarak OpenCV tabanlı tespit kullanır. Daha iyi sonuçlar için ONNX modeli ekleyebilirsiniz:

### Yöntem 1: Hazır Model (Önerilen)

1. Türk plaka tanıma ONNX modelini indirin:
   - [Roboflow Universe](https://universe.roboflow.com/)
   - "Turkish License Plate" araması yapın
   - YOLOv8 ONNX formatında model seçin

2. İndirilen modeli şuraya kopyalayın:
   ```
   backend/models/plate_detector.onnx
   ```

3. Servisleri yeniden başlatın

### Yöntem 2: Kendi Modelinizi Eğitin

```bash
cd backend
python train_custom_model.py
```

**Not**: Eğitim için veri setine ihtiyacınız var.

---

## ❓ Sorun Giderme

### Kamera Açılmıyor

**Sebep**: Kamera başka bir uygulama tarafından kullanılıyor

**Çözüm**:
1. Zoom, Skype, Teams gibi uygulamaları kapatın
2. Görev Yöneticisi'nden kamera kullanan uygulamaları sonlandırın
3. Bilgisayarı yeniden başlatın

**Sebep**: Kamera izinleri verilmemiş

**Çözüm**:
1. Windows Ayarlar > Gizlilik > Kamera
2. "Uygulamaların kameraya erişimine izin ver" açık olmalı
3. Tarayıcı kamera izinlerini kontrol edin

### OCR Çalışmıyor

**Sebep**: EasyOCR ilk çalışmada model dosyalarını indiriyor

**Çözüm**:
1. İlk çalıştırmada 1-2 dakika bekleyin
2. İnternet bağlantınızı kontrol edin
3. Backend loglarını kontrol edin

### Plakalar Yanlış Okuyor

**Çözüm**:
1. Plakayı daha yakına getirin
2. Işıklandırmayı iyileştirin
3. Plaka açısını düzeltin (direkt önden)
4. ONNX modeli ekleyin (daha doğru)

### "Module Not Found" Hatası

**Çözüm**:
```bash
cd backend
venv\Scripts\activate
pip install -r requirements.txt
```

### Port Zaten Kullanımda

**Hata**: `Address already in use: 8001`

**Çözüm**:
```bash
# Windows
netstat -ano | findstr :8001
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:8001 | xargs kill -9
```

### Yavaş Çalışma

**Çözüm**:
1. Diğer uygulamaları kapatın
2. Kamera çözünürlüğünü düşürün (server.py içinde)
3. Frame işleme aralığını artırın

---

## 📂 Proje Yapısı

```
plate-recognition-system/
├── backend/
│   ├── server.py              # FastAPI ana sunucu
│   ├── plate_detector.py      # YOLOv8 + OCR mantigi
│   ├── requirements.txt       # Python kutuphaneleri
│   ├── .env                   # Ortam degiskenleri
│   └── models/                # ONNX model klasoru
│       └── plate_detector.onnx
│
├── frontend/
│   ├── src/
│   │   ├── App.js            # Ana React bileseni
│   │   ├── App.css           # Genel stiller
│   │   └── components/
│   │       └── Dashboard.js  # Ana dashboard
│   ├── package.json          # Node.js kutuphaneleri
│   └── .env                  # Frontend degiskenleri
│
├── setup.bat                 # Otomatik kurulum
├── RUN_LOCAL.bat            # Sistemi baslat
├── test_camera.py           # Kamera test scripti
└── README.md                # Dokumantasyon
```

---

## 🔐 Güvenlik

- Kamera akışı sadece lokal ağda çalışır
- Görüntüler kaydedilmez (sadece plaka metni)
- MongoDB lokal olarak çalışır
- HTTPS kullanımı önerilir (production için)

---

## 🌐 Production Deployment

Canlı ortama almak için:

1. **MongoDB**: Cloud MongoDB kullanın (MongoDB Atlas)
2. **Backend**: Heroku, AWS, veya DigitalOcean'a deploy edin
3. **Frontend**: Vercel, Netlify, veya AWS S3'e deploy edin
4. **HTTPS**: SSL sertifikası ekleyin
5. **Kamera**: IP kamera desteği ekleyin

---

## 📊 Performans İpuçları

### Doğruluğu Artırma

1. **ONNX Model Kullanın**: %30-50 daha doğru
2. **Işıklandırma**: Plakanın iyi aydınlatılmış olması önemli
3. **Kamera Kalitesi**: 720p veya daha yüksek çözünürlük
4. **Açı**: Plakaya direkt önden bakın
5. **Mesafe**: 1-3 metre ideal mesafe

### Hızı Artırma

1. **GPU Kullanımı**: CUDA destekli GPU ile çalıştırın
2. **Frame Skip**: Daha fazla frame atlayın (5 yerine 10)
3. **Çözünürlük**: 720p yerine 480p kullanın
4. **Thread Pool**: İşlem havuzunu büyütün

---

## 📞 Destek

Sorun yaşıyorsanız:

1. **Logları Kontrol Edin**:
   ```bash
   # Backend logs
   tail -f backend/logs/app.log
   
   # Frontend logs
   # Browser console'u açın (F12)
   ```

2. **Test Scripti Çalıştırın**:
   ```bash
   python test_camera.py
   ```

3. **Sistemk Bilgilerini Toplayın**:
   - Python versiyonu: `python --version`
   - Node.js versiyonu: `node --version`
   - İşletim sistemi
   - Kamera modeli

---

## 📝 Sık Sorulan Sorular

**S: Hangi plaka formatlarını destekliyor?**  
C: Türk plaka formatları (34 ABC 1234, 34 AB 12345)

**S: Kaç plaka aynı anda tespit edilebilir?**  
C: Görüntüdeki tüm plakalar tespit edilir

**S: İnternet gerekli mi?**  
C: İlk kurulum için evet (kütüphane indirme), sonrası hayır

**S: Ticari kullanım yapabilir miyim?**  
C: MIT lisansı ile evet (ONNX model lisansını kontrol edin)

**S: Mobil uygulaması var mı?**  
C: Şu an sadece web, mobil desteği planlanıyor

---

## 🎓 Teknoloji Stack

### Backend
- **FastAPI**: Modern Python web framework
- **YOLOv8**: Nesne tespit modeli
- **ONNX Runtime**: Model inference
- **EasyOCR**: Optik karakter tanıma
- **OpenCV**: Görüntü işleme
- **MongoDB**: NoSQL veritabanı

### Frontend
- **React**: UI kütüphanesi
- **Tailwind CSS**: Utility-first CSS
- **Font Awesome**: İkon kütüphanesi
- **Sortable.js**: Drag & drop
- **Axios**: HTTP client

---

## 📜 Lisans

MIT License - Ticari kullanım dahil serbest

---

## 🙏 Teşekkürler

- Ultralytics YOLOv8
- EasyOCR
- Roboflow
- OpenCV Community

---

**Evo Teknoloji** © 2025

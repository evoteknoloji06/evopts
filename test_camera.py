#!/usr/bin/env python3
import cv2
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from plate_detector_optimized import PlateDetectorOptimized

def test_camera():
    print("="*60)
    print("EVO TEKNOLOJI - PLAKA TANIMA TEST")
    print("="*60)
    print()
    
    print("[1/3] Kamera erişimi test ediliyor...")
    camera = cv2.VideoCapture(0)
    
    if not camera.isOpened():
        print("✗ HATA: Kamera açılamadı!")
        print("   - Kameranın bağlı olduğundan emin olun")
        print("   - Başka bir uygulama kamerayı kullanmıyor olmalı")
        return False
    
    print("✓ Kamera açıldı")
    
    success, frame = camera.read()
    if not success:
        print("✗ HATA: Kameradan görüntü okunamadı!")
        camera.release()
        return False
    
    print(f"✓ Kamera çözünürlüğü: {frame.shape[1]}x{frame.shape[0]}")
    camera.release()
    print()
    
    print("[2/3] Plaka tanıma sistemi başlatılıyor...")
    detector = PlateDetectorOptimized()
    print("✓ Plaka tanıma sistemi hazır")
    print()
    
    print("[3/3] Canlı plaka tanıma testi başlıyor...")
    print("---")
    print("KOMUTLAR:")
    print("  'q' tuşu: Çıkış")
    print("  's' tuşu: Ekran görüntüsü kaydet")
    print("---")
    print()
    print("Kameraya bir plaka gösterin...")
    print()
    
    camera = cv2.VideoCapture(0)
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    
    if not camera.isOpened():
        print("✗ HATA: Kamera tekrar açılamadı!")
        return False
    
    frame_count = 0
    detection_count = 0
    last_detected_plates = []
    
    while True:
        success, frame = camera.read()
        if not success:
            break
        
        frame_count += 1
        
        # Her 5. frame'i işle
        if frame_count % 5 == 0:
            results = detector.detect_plate(frame)
            
            if results and len(results) > 0:
                for result in results:
                    plate_text = result.get('plate_text', '')
                    confidence = result.get('confidence', 0)
                    bbox = result.get('bbox', [])\n                    \n                    if plate_text and len(plate_text) >= 5:\n                        detection_count += 1\n                        \n                        # Konsola yazdır\n                        print(f\"\\n🎯 TESPİT #{detection_count}\")\n                        print(f\"   Plaka: {plate_text}\")\n                        print(f\"   Güven: %{int(confidence * 100)}\")\n                        print(f\"   Frame: {frame_count}\")\n                        \n                        last_detected_plates.append(plate_text)\n                        if len(last_detected_plates) > 10:\n                            last_detected_plates.pop(0)\n                        \n                        # Çerçeveye çiz\n                        if len(bbox) == 4:\n                            x1, y1, x2, y2 = map(int, bbox)\n                            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 3)\n                            \n                            cv2.rectangle(frame, (x1, y1 - 35), (x2, y1), (0, 255, 0), -1)\n                            cv2.putText(frame, f\"{plate_text} (%{int(confidence*100)})\", \n                                      (x1 + 5, y1 - 10),\n                                      cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)\n        \n        # Bilgi overlay\n        cv2.rectangle(frame, (10, 10), (400, 100), (0, 0, 0), -1)\n        cv2.putText(frame, \"EVO TEKNOLOJI\", (20, 35),\n                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (16, 185, 129), 2)\n        cv2.putText(frame, f\"Frame: {frame_count} | Tespit: {detection_count}\", \n                   (20, 65), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)\n        cv2.putText(frame, \"'q' = Cikis | 's' = Kaydet\", \n                   (20, 85), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)\n        \n        # Göster\n        cv2.imshow('Plaka Tanima Testi - EVO TEKNOLOJI', frame)\n        \n        key = cv2.waitKey(1) & 0xFF\n        if key == ord('q'):\n            break\n        elif key == ord('s'):\n            filename = f'plaka_test_{detection_count}.jpg'\n            cv2.imwrite(filename, frame)\n            print(f\"\\n✓ Görüntü kaydedildi: {filename}\")\n    \n    camera.release()\n    cv2.destroyAllWindows()\n    \n    print(\"\\n\")\n    print(\"=\"*60)\n    print(\"TEST SONUÇLARI\")\n    print(\"=\"*60)\n    print(f\"Toplam işlenen frame: {frame_count}\")\n    print(f\"Toplam tespit: {detection_count}\")\n    if frame_count > 0:\n        print(f\"Tespit oranı: %{(detection_count/frame_count*100):.2f}\")\n    print(f\"Tespit edilen plakalar: {len(set(last_detected_plates))} benzersiz\")\n    if last_detected_plates:\n        print(\"\\nSon 10 tespit:\")\n        for i, plate in enumerate(last_detected_plates[-10:], 1):\n            print(f\"  {i}. {plate}\")\n    print(\"=\"*60)\n    print(\"\\nTest tamamlandı!\")\n    \n    return True\n\nif __name__ == \"__main__\":\n    try:\n        test_camera()\n    except KeyboardInterrupt:\n        print(\"\\n\\nTest kullanıcı tarafından durduruldu.\")\n    except Exception as e:\n        print(f\"\\n\\n✗ HATA: {e}\")\n        import traceback\n        traceback.print_exc()\n
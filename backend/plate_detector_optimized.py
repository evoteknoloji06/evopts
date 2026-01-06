import cv2
import numpy as np
import logging
from pathlib import Path
import re
import onnxruntime as ort
from typing import List, Dict, Optional
import threading
import queue
import time

logger = logging.getLogger(__name__)

class PlateDetectorOptimized:
    def __init__(self):
        self.model_path = Path(__file__).parent / 'models' / 'plate_detector.onnx'
        self.session = None
        self.reader = None
        self.input_size = (640, 640)
        self.conf_threshold = 0.4
        self.iou_threshold = 0.45
        
        self.frame_skip = 2
        self.last_detections = []
        self.detection_cache = {}
        self.cache_timeout = 2.0
        
        self.processing_queue = queue.Queue(maxsize=3)
        self.result_queue = queue.Queue(maxsize=10)
        self.is_running = True
        self.worker_thread = None
        
        self._initialize_models()
        self._start_background_worker()
    
    def _initialize_models(self):
        try:
            if self.model_path.exists() and self.model_path.stat().st_size > 1000:
                logger.info(f"Loading ONNX model: {self.model_path}")
                sess_options = ort.SessionOptions()
                sess_options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
                sess_options.intra_op_num_threads = 2
                
                self.session = ort.InferenceSession(
                    str(self.model_path),
                    sess_options,
                    providers=['CPUExecutionProvider']
                )
                logger.info("✓ ONNX model loaded")
            else:
                logger.warning("ONNX model not found, using optimized contour detection")
            
            logger.info("Initializing EasyOCR...")
            try:
                import easyocr
                self.reader = easyocr.Reader(
                    ['en'],
                    gpu=False,
                    verbose=False,
                    model_storage_directory='/tmp/easyocr_models'
                )
                logger.info("✓ EasyOCR initialized")
            except Exception as e:
                logger.error(f"EasyOCR failed: {e}")
                self.reader = None
            
        except Exception as e:
            logger.error(f"Model initialization error: {e}")
    
    def _start_background_worker(self):
        self.worker_thread = threading.Thread(target=self._background_worker, daemon=True)
        self.worker_thread.start()
        logger.info("✓ Background worker started")
    
    def _background_worker(self):
        while self.is_running:
            try:
                if not self.processing_queue.empty():
                    frame, bbox, detection_id = self.processing_queue.get(timeout=0.1)
                    plate_text = self._perform_ocr(frame, bbox)
                    
                    if plate_text:
                        self.result_queue.put({
                            'id': detection_id,
                            'plate_text': plate_text,
                            'bbox': bbox,
                            'timestamp': time.time()
                        })
                else:
                    time.sleep(0.01)
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Background worker error: {e}")
    
    def _detect_with_contours(self, image: np.ndarray) -> List[Dict]:
        """Optimized contour detection - SADECE PLAKALAR"""
        detections = []
        
        try:
            h_img, w_img = image.shape[:2]
            
            # Gri tonlama
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Bilateral filter - gürültü azaltma ama kenarları koru
            gray = cv2.bilateralFilter(gray, 11, 17, 17)
            
            # Adaptive threshold - plakaları daha iyi yakala
            thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                          cv2.THRESH_BINARY, 11, 2)
            
            # Edge detection - daha hassas parametreler
            edged = cv2.Canny(thresh, 50, 200)
            
            # Morphological operations - plaka şekillerini iyileştir
            kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
            edged = cv2.morphologyEx(edged, cv2.MORPH_CLOSE, kernel)
            
            # Konturları bul
            contours, _ = cv2.findContours(edged, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Büyükten küçüğe sırala
            contours = sorted(contours, key=cv2.contourArea, reverse=True)[:20]
            
            for contour in contours:
                area = cv2.contourArea(contour)
                
                # Çok küçük alanları atla
                if area < 500:
                    continue
                
                # Bounding box
                x, y, w, h = cv2.boundingRect(contour)
                
                # Görüntünün çok büyük kısmını kaplayan bölgeleri atla
                if w > w_img * 0.8 or h > h_img * 0.8:
                    continue
                
                # Aspect ratio - Türk plakaları yaklaşık 5:1 oranında
                aspect_ratio = w / float(h)
                
                # SADECE PLAKA BÜYÜKLÜĞÜNDE VE ORANINDA OLANLARI AL
                if 3.0 < aspect_ratio < 6.5:  # Daha dar aralık
                    # Minimum boyut kontrolü
                    if w > 80 and h > 15:
                        # Maksimum boyut kontrolü - çok büyük olanlar plaka değil
                        if w < w_img * 0.6 and h < h_img * 0.4:
                            # Alan/çevre oranı - dikdörtgen benzeri şekiller
                            perimeter = cv2.arcLength(contour, True)
                            if perimeter > 0:
                                circularity = 4 * np.pi * area / (perimeter * perimeter)
                                
                                # Daha dikdörtgen şekiller (plakalar)
                                if circularity > 0.2:  # 0 = çizgi, 1 = daire
                                    # Kontur karşılaştırma - dikdörtgene ne kadar yakın
                                    peri = cv2.arcLength(contour, True)
                                    approx = cv2.approxPolyDP(contour, 0.02 * peri, True)
                                    
                                    # 4-8 köşeli şekiller (plakalar genelde dikdörtgen)
                                    if 4 <= len(approx) <= 8:
                                        confidence = min(0.75, circularity * 0.9)
                                        
                                        detections.append({
                                            'bbox': [x, y, x + w, y + h],
                                            'confidence': confidence
                                        })
                                        
                                        # En fazla 3 tespit
                                        if len(detections) >= 3:
                                            break
        
        except Exception as e:
            logger.error(f"Contour detection error: {e}")
        
        return detections
    
    def _clean_plate_text(self, text: str) -> str:
        """Türk plaka formatını temizle"""
        text = re.sub(r'[^A-Z0-9]', '', text.upper())
        
        # Türk plaka pattern: 34 ABC 1234
        patterns = [
            r'(\d{2})([A-Z]{1,3})(\d{2,5})',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                city, letters, numbers = match.groups()
                if len(letters) <= 3 and len(numbers) <= 5 and len(numbers) >= 2:
                    return f"{city} {letters} {numbers}"
        
        # En az 5 karakter varsa kabul et
        return text if len(text) >= 5 else ''
    
    def _perform_ocr(self, image: np.ndarray, bbox: List[int]) -> Optional[str]:
        """Optimize edilmiş OCR"""
        if self.reader is None:
            return None
            
        try:
            x1, y1, x2, y2 = bbox
            padding = 5
            x1 = max(0, x1 - padding)
            y1 = max(0, y1 - padding)
            x2 = min(image.shape[1], x2 + padding)
            y2 = min(image.shape[0], y2 + padding)
            
            plate_img = image[y1:y2, x1:x2]
            if plate_img.size == 0:
                return None
            
            # Boyutu büyüt - OCR için daha iyi
            plate_gray = cv2.cvtColor(plate_img, cv2.COLOR_BGR2GRAY)
            plate_gray = cv2.resize(plate_gray, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC)
            
            # Contrast artırma
            plate_gray = cv2.equalizeHist(plate_gray)
            
            # Thresholding
            _, plate_gray = cv2.threshold(plate_gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            # OCR
            result = self.reader.readtext(plate_gray, detail=0, paragraph=True, batch_size=1)
            
            if result and len(result) > 0:
                text = ' '.join(result)
                cleaned_text = self._clean_plate_text(text)
                return cleaned_text if cleaned_text else None
            
        except Exception as e:
            logger.error(f"OCR error: {e}")
        
        return None
    
    def detect_plate_fast(self, image: np.ndarray) -> tuple:
        """Hızlı tespit - arka planda OCR"""
        results = []
        
        # Kontur tabanlı tespit
        detections = self._detect_with_contours(image)
        
        for detection in detections:
            detection_id = str(time.time())
            bbox = detection['bbox']
            confidence = detection['confidence']
            
            # OCR için kuyruğa ekle
            if not self.processing_queue.full():
                try:
                    self.processing_queue.put_nowait((image.copy(), bbox, detection_id))
                except queue.Full:
                    pass
            
            results.append({
                'bbox': bbox,
                'confidence': confidence,
                'detection_id': detection_id
            })
        
        # Hazır OCR sonuçlarını al
        ready_results = []
        while not self.result_queue.empty():
            try:
                result = self.result_queue.get_nowait()
                ready_results.append(result)
            except queue.Empty:
                break
        
        return results, ready_results
    
    def detect_plate(self, image: np.ndarray) -> List[Dict]:
        """Standart senkron tespit"""
        results = []
        
        detections = self._detect_with_contours(image)
        
        for detection in detections:
            bbox = detection['bbox']
            confidence = detection['confidence']
            plate_text = self._perform_ocr(image, bbox)
            
            if plate_text:
                results.append({
                    'bbox': bbox,
                    'plate_text': plate_text,
                    'confidence': confidence
                })
        
        return results
    
    def cleanup(self):
        """Kaynakları temizle"""
        self.is_running = False
        if self.worker_thread:
            self.worker_thread.join(timeout=1)

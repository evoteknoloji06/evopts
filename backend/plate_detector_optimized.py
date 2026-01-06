import cv2
import numpy as np
import logging
from pathlib import Path
import re
import onnxruntime as ort
from typing import List, Dict, Optional
import easyocr
import threading
import queue
import time

logger = logging.getLogger(__name__)

class PlateDetectorOptimized:
    """Optimized Plate Detector with background processing for commercial use"""
    
    def __init__(self):
        self.model_path = Path(__file__).parent / 'models' / 'plate_detector.onnx'
        self.session = None
        self.reader = None
        self.input_size = (640, 640)
        self.conf_threshold = 0.35
        self.iou_threshold = 0.45
        
        # Performance optimization
        self.frame_skip = 2  # Process every 2nd frame
        self.last_detections = []
        self.detection_cache = {}
        self.cache_timeout = 2.0  # seconds
        
        # Background processing
        self.processing_queue = queue.Queue(maxsize=5)
        self.result_queue = queue.Queue(maxsize=10)
        self.is_running = True
        self.worker_thread = None
        
        # Initialize models
        self._initialize_models()
        self._start_background_worker()
    
    def _initialize_models(self):
        """Initialize ONNX and OCR models with optimization"""
        try:
            if self.model_path.exists():
                logger.info(f"Loading ONNX model: {self.model_path}")
                # Enable optimizations
                sess_options = ort.SessionOptions()
                sess_options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
                sess_options.intra_op_num_threads = 2
                
                self.session = ort.InferenceSession(
                    str(self.model_path),
                    sess_options,
                    providers=['CPUExecutionProvider']
                )
                logger.info("✓ ONNX model loaded successfully")
            else:
                logger.warning(f"ONNX model not found, using fallback detection")
            
            # Initialize EasyOCR with optimizations
            logger.info("Initializing EasyOCR...")
            self.reader = easyocr.Reader(
                ['en'],
                gpu=False,
                verbose=False,
                quantize=True,
                model_storage_directory='/tmp/easyocr_models'
            )
            logger.info("✓ EasyOCR initialized")
            
        except Exception as e:
            logger.error(f"Model initialization error: {e}")
    
    def _start_background_worker(self):
        """Start background thread for OCR processing"""
        self.worker_thread = threading.Thread(target=self._background_worker, daemon=True)
        self.worker_thread.start()
        logger.info("✓ Background worker started")
    
    def _background_worker(self):
        """Background worker for OCR processing"""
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
    
    def _preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """Fast image preprocessing for ONNX"""
        img = cv2.resize(image, self.input_size, interpolation=cv2.INTER_LINEAR)
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        img = img.astype(np.float32) / 255.0
        img = np.transpose(img, (2, 0, 1))
        img = np.expand_dims(img, axis=0)
        return img
    
    def _detect_with_onnx(self, image: np.ndarray) -> List[Dict]:
        """Fast ONNX inference"""
        if self.session is None:
            return []
        
        try:
            input_tensor = self._preprocess_image(image)
            input_name = self.session.get_inputs()[0].name
            outputs = self.session.run(None, {input_name: input_tensor})
            return self._process_yolo_output(outputs[0], image.shape)
        except Exception as e:
            logger.error(f"ONNX inference error: {e}")
            return []
    
    def _process_yolo_output(self, output: np.ndarray, image_shape: tuple) -> List[Dict]:
        """Process YOLOv8 output with NMS"""
        detections = []
        
        try:
            output = output[0]
            if len(output.shape) == 2:
                output = output.T
            
            boxes = output[:, :4]
            scores = output[:, 4:].max(axis=1)
            
            mask = scores > self.conf_threshold
            boxes = boxes[mask]
            scores = scores[mask]
            
            # Apply NMS
            if len(boxes) > 0:
                indices = cv2.dnn.NMSBoxes(
                    boxes.tolist(),
                    scores.tolist(),
                    self.conf_threshold,
                    self.iou_threshold
                )
                
                if len(indices) > 0:
                    indices = indices.flatten()
                    boxes = boxes[indices]
                    scores = scores[indices]
            
            h, w = image_shape[:2]
            scale_x = w / self.input_size[0]
            scale_y = h / self.input_size[1]
            
            for box, score in zip(boxes, scores):
                x1, y1, x2, y2 = box
                x1 = int(x1 * scale_x)
                y1 = int(y1 * scale_y)
                x2 = int(x2 * scale_x)
                y2 = int(y2 * scale_y)
                
                detections.append({
                    'bbox': [x1, y1, x2, y2],
                    'confidence': float(score)
                })
        
        except Exception as e:
            logger.error(f"Output processing error: {e}")
        
        return detections
    
    def _detect_with_contours(self, image: np.ndarray) -> List[Dict]:
        """Fast contour-based detection"""
        detections = []
        
        try:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            gray = cv2.bilateralFilter(gray, 9, 75, 75)
            edged = cv2.Canny(gray, 30, 150)
            
            contours, _ = cv2.findContours(edged, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
            contours = sorted(contours, key=cv2.contourArea, reverse=True)[:15]
            
            h, w = image.shape[:2]
            
            for contour in contours:
                peri = cv2.arcLength(contour, True)
                approx = cv2.approxPolyDP(contour, 0.02 * peri, True)
                
                if len(approx) >= 4:
                    x, y, w_box, h_box = cv2.boundingRect(approx)
                    aspect_ratio = w_box / float(h_box)
                    
                    if 2.0 < aspect_ratio < 7.0 and w_box > 60 and h_box > 15:
                        detections.append({
                            'bbox': [x, y, x + w_box, y + h_box],
                            'confidence': 0.65
                        })
                        if len(detections) >= 3:
                            break
        
        except Exception as e:
            logger.error(f"Contour detection error: {e}")
        
        return detections
    
    def _clean_plate_text(self, text: str) -> str:
        """Clean Turkish plate format"""
        text = re.sub(r'[^A-Z0-9]', '', text.upper())
        
        # Turkish patterns
        patterns = [
            r'(\d{2})([A-Z]{1,3})(\d{2,5})',
            r'(\d{2})\s*([A-Z]{1,3})\s*(\d{2,5})',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                city, letters, numbers = match.groups()
                if len(letters) <= 3 and len(numbers) <= 5:
                    return f"{city} {letters} {numbers}"
        
        return text if len(text) >= 5 else ''
    
    def _perform_ocr(self, image: np.ndarray, bbox: List[int]) -> Optional[str]:
        """Optimized OCR"""
        try:
            x1, y1, x2, y2 = bbox
            padding = 3
            x1 = max(0, x1 - padding)
            y1 = max(0, y1 - padding)
            x2 = min(image.shape[1], x2 + padding)
            y2 = min(image.shape[0], y2 + padding)
            
            plate_img = image[y1:y2, x1:x2]
            if plate_img.size == 0:
                return None
            
            # Fast preprocessing
            plate_gray = cv2.cvtColor(plate_img, cv2.COLOR_BGR2GRAY)
            plate_gray = cv2.resize(plate_gray, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_LINEAR)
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
    
    def detect_plate_fast(self, image: np.ndarray) -> List[Dict]:
        """Fast detection with background OCR processing"""
        results = []
        
        # Detect plates
        detections = self._detect_with_onnx(image)
        if not detections:
            detections = self._detect_with_contours(image)
        
        # Queue OCR processing in background
        for detection in detections:
            detection_id = str(time.time())
            bbox = detection['bbox']
            confidence = detection['confidence']
            
            # Add to processing queue if not full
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
        
        # Get any ready results from background processing
        ready_results = []
        while not self.result_queue.empty():
            try:
                result = self.result_queue.get_nowait()
                ready_results.append(result)
            except queue.Empty:
                break
        
        return results, ready_results
    
    def detect_plate(self, image: np.ndarray) -> List[Dict]:
        """Standard synchronous detection"""
        results = []
        
        detections = self._detect_with_onnx(image)
        if not detections:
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
        """Cleanup resources"""
        self.is_running = False
        if self.worker_thread:
            self.worker_thread.join(timeout=1)

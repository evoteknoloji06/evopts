import cv2
import numpy as np
import logging
from pathlib import Path
import re
import onnxruntime as ort
from typing import List, Dict, Optional
import easyocr

logger = logging.getLogger(__name__)

class PlateDetector:
    def __init__(self):
        """Initialize YOLOv8 ONNX plate detector and OCR reader"""
        self.model_path = Path(__file__).parent / 'models' / 'plate_detector.onnx'
        self.session = None
        self.reader = None
        self.input_size = (640, 640)
        self.conf_threshold = 0.4
        self.iou_threshold = 0.5
        
        # Initialize models
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize ONNX and OCR models"""
        try:
            # Check if ONNX model exists
            if self.model_path.exists():
                logger.info(f"Loading ONNX model from {self.model_path}")
                self.session = ort.InferenceSession(
                    str(self.model_path),
                    providers=['CPUExecutionProvider']
                )
                logger.info("ONNX model loaded successfully")
            else:
                logger.warning(f"ONNX model not found at {self.model_path}")
                logger.info("Using fallback: OpenCV Cascade Classifier")
            
            # Initialize EasyOCR for Turkish plates
            logger.info("Initializing EasyOCR for Turkish language...")
            self.reader = easyocr.Reader(['en'], gpu=False, verbose=False)
            logger.info("EasyOCR initialized successfully")
            
        except Exception as e:
            logger.error(f"Model initialization error: {e}")
            logger.info("Using fallback detection methods")
    
    def _preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """Preprocess image for ONNX model"""
        # Resize
        img = cv2.resize(image, self.input_size)
        # Convert BGR to RGB
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        # Normalize
        img = img.astype(np.float32) / 255.0
        # Transpose to NCHW format
        img = np.transpose(img, (2, 0, 1))
        # Add batch dimension
        img = np.expand_dims(img, axis=0)
        return img
    
    def _detect_with_onnx(self, image: np.ndarray) -> List[Dict]:
        """Detect plates using ONNX model"""
        if self.session is None:
            return []
        
        try:
            # Preprocess
            input_tensor = self._preprocess_image(image)
            
            # Run inference
            input_name = self.session.get_inputs()[0].name
            outputs = self.session.run(None, {input_name: input_tensor})
            
            # Process outputs (YOLOv8 format)
            detections = self._process_yolo_output(outputs[0], image.shape)
            return detections
            
        except Exception as e:
            logger.error(f"ONNX inference error: {e}")
            return []
    
    def _process_yolo_output(self, output: np.ndarray, image_shape: tuple) -> List[Dict]:
        """Process YOLOv8 ONNX output"""
        detections = []
        
        try:
            # YOLOv8 output shape: [batch, 84, 8400] or similar
            output = output[0]  # Remove batch dimension
            
            if len(output.shape) == 2:
                output = output.T  # Transpose to [8400, 84]
            
            # Extract boxes and scores
            boxes = output[:, :4]
            scores = output[:, 4:].max(axis=1)
            
            # Filter by confidence
            mask = scores > self.conf_threshold
            boxes = boxes[mask]
            scores = scores[mask]
            
            # Scale boxes to original image size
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
        """Fallback: Detect plates using contour detection"""
        detections = []
        
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Apply bilateral filter to reduce noise
            gray = cv2.bilateralFilter(gray, 11, 17, 17)
            
            # Edge detection
            edged = cv2.Canny(gray, 30, 200)
            
            # Find contours
            contours, _ = cv2.findContours(edged.copy(), cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
            contours = sorted(contours, key=cv2.contourArea, reverse=True)[:10]
            
            h, w = image.shape[:2]
            
            for contour in contours:
                peri = cv2.arcLength(contour, True)
                approx = cv2.approxPolyDP(contour, 0.018 * peri, True)
                
                # Look for rectangular shapes
                if len(approx) == 4:
                    x, y, w_box, h_box = cv2.boundingRect(approx)
                    aspect_ratio = w_box / float(h_box)
                    
                    # Turkish plate aspect ratio is approximately 5:1 to 6:1
                    if 2.0 < aspect_ratio < 7.0 and w_box > 80 and h_box > 20:
                        detections.append({
                            'bbox': [x, y, x + w_box, y + h_box],
                            'confidence': 0.6
                        })
        
        except Exception as e:
            logger.error(f"Contour detection error: {e}")
        
        return detections
    
    def _clean_plate_text(self, text: str) -> str:
        """Clean and format Turkish plate text"""
        # Remove special characters and spaces
        text = re.sub(r'[^A-Z0-9]', '', text.upper())
        
        # Turkish plate format: 34 ABC 1234 or 34 AB 12345
        # Try to match Turkish plate patterns
        patterns = [
            r'(\d{2})([A-Z]{1,3})(\d{2,5})',  # 34ABC1234
            r'(\d{2})\s*([A-Z]{1,3})\s*(\d{2,5})',  # 34 ABC 1234
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                city, letters, numbers = match.groups()
                return f"{city} {letters} {numbers}"
        
        return text if len(text) >= 5 else ''
    
    def _perform_ocr(self, image: np.ndarray, bbox: List[int]) -> Optional[str]:
        """Perform OCR on detected plate region"""
        try:
            x1, y1, x2, y2 = bbox
            
            # Add padding
            padding = 5
            x1 = max(0, x1 - padding)
            y1 = max(0, y1 - padding)
            x2 = min(image.shape[1], x2 + padding)
            y2 = min(image.shape[0], y2 + padding)
            
            # Crop plate region
            plate_img = image[y1:y2, x1:x2]
            
            if plate_img.size == 0:
                return None
            
            # Preprocess for better OCR
            plate_gray = cv2.cvtColor(plate_img, cv2.COLOR_BGR2GRAY)
            plate_gray = cv2.resize(plate_gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
            plate_gray = cv2.threshold(plate_gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
            
            # Perform OCR
            result = self.reader.readtext(plate_gray, detail=0, paragraph=True)
            
            if result and len(result) > 0:
                text = ' '.join(result)
                cleaned_text = self._clean_plate_text(text)
                return cleaned_text if cleaned_text else None
            
        except Exception as e:
            logger.error(f"OCR error: {e}")
        
        return None
    
    def detect_plate(self, image: np.ndarray) -> List[Dict]:
        """Main detection method"""
        results = []
        
        # Try ONNX detection first
        detections = self._detect_with_onnx(image)
        
        # Fallback to contour detection if ONNX fails
        if not detections:
            detections = self._detect_with_contours(image)
        
        # Perform OCR on detected plates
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

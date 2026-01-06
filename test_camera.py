#!/usr/bin/env python3
"""Test script to verify camera access and plate detection"""

import cv2
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from plate_detector import PlateDetector

def test_camera():
    """Test camera access"""
    print("Testing camera access...")
    camera = cv2.VideoCapture(0)
    
    if not camera.isOpened():
        print("❌ ERROR: Cannot open camera!")
        print("   Please check:")
        print("   1. Camera is connected")
        print("   2. Camera is not being used by another application")
        print("   3. Camera permissions are granted")
        return False
    
    print("✓ Camera opened successfully")
    
    # Try to read a frame
    success, frame = camera.read()
    if not success:
        print("❌ ERROR: Cannot read frame from camera!")
        camera.release()
        return False
    
    print(f"✓ Camera frame size: {frame.shape[1]}x{frame.shape[0]}")
    camera.release()
    return True

def test_plate_detection():
    """Test plate detection with live camera"""
    print("\nInitializing plate detector...")
    detector = PlateDetector()
    print("✓ Plate detector initialized")
    
    print("\nOpening camera for plate detection test...")
    camera = cv2.VideoCapture(0)
    
    if not camera.isOpened():
        print("❌ ERROR: Cannot open camera!")
        return
    
    print("✓ Camera ready")
    print("\nPress 'q' to quit, 's' to save a frame\n")
    print("Show a license plate to the camera...")
    
    frame_count = 0
    detection_count = 0
    
    while True:
        success, frame = camera.read()
        if not success:
            break
        
        frame_count += 1
        
        # Process every 5th frame for performance
        if frame_count % 5 == 0:
            results = detector.detect_plate(frame)
            
            if results and len(results) > 0:
                detection_count += 1
                print(f"\n🎯 Detection #{detection_count}:")
                
                for result in results:
                    plate_text = result.get('plate_text', '')
                    confidence = result.get('confidence', 0)
                    bbox = result.get('bbox', [])
                    
                    print(f"   Plate: {plate_text}")
                    print(f"   Confidence: {confidence:.2%}")
                    
                    if len(bbox) == 4:
                        x1, y1, x2, y2 = map(int, bbox)
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                        
                        label = f"{plate_text} ({confidence:.2f})"
                        cv2.rectangle(frame, (x1, y1 - 30), (x2, y1), (0, 255, 0), -1)
                        cv2.putText(frame, label, (x1 + 5, y1 - 8),
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
        
        # Display frame
        cv2.putText(frame, f"Frames: {frame_count} | Detections: {detection_count}", 
                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, "Press 'q' to quit, 's' to save", 
                   (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        cv2.imshow('Plate Detection Test', frame)
        
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('s'):
            filename = f'plate_detection_{detection_count}.jpg'
            cv2.imwrite(filename, frame)
            print(f"✓ Frame saved as {filename}")
    
    camera.release()
    cv2.destroyAllWindows()
    
    print(f"\n\n=== Test Summary ===")
    print(f"Total frames processed: {frame_count}")
    print(f"Total detections: {detection_count}")
    print(f"Detection rate: {(detection_count/frame_count*100):.2f}%")

if __name__ == "__main__":
    print("="*60)
    print("Evo Teknoloji - Plate Recognition System Test")
    print("="*60)
    
    # Test camera access
    if not test_camera():
        print("\nPlease fix camera issues before continuing.")
        sys.exit(1)
    
    # Test plate detection
    input("\nPress ENTER to start plate detection test...")
    test_plate_detection()
    
    print("\nTest completed!")

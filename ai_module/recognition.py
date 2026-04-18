import json
import numpy as np
from ai_module.face_detection import FaceDetector
from ai_module.face_encoing import FaceEncoder

class FaceRecognizer:
    def __init__(self):
        self.detector = FaceDetector()
        self.encoder = FaceEncoder()
    
    def register_face(self, image):
        faces = self.detector.detect_faces(image)
        if len(faces) == 0:
            return None, "No face detected"
        if len(faces) > 1:
            return None, "Multiple faces detected"
        
        face = self.detector.extract_face(image, faces[0])
        encoding = self.encoder.get_simple_encoding(face)
        if encoding is None:
            return None, "Failed to encode face"
        
        return encoding, "Success"
    
    def recognize_face(self, image, known_encodings):
        faces = self.detector.detect_faces(image)
        if len(faces) == 0:
            return None, "No face detected"
        
        face = self.detector.extract_face(image, faces[0])
        encoding = self.encoder.get_simple_encoding(face)
        if encoding is None:
            return None, "Failed to encode face"
        
        best_match = None
        best_similarity = -1
        
        for user_id, known_encoding in known_encodings.items():
            similarity = self._calculate_similarity(encoding, known_encoding)
            if similarity > best_similarity and similarity > 0.7:
                best_similarity = similarity
                best_match = user_id
        
        if best_match:
            return best_match, f"Recognized with similarity {best_similarity:.2f}"
        else:
            return None, "Face not recognized"
    
    def _calculate_similarity(self, enc1, enc2):
        import cv2
        enc1_np = np.array(enc1, dtype=np.float32)
        enc2_np = np.array(enc2, dtype=np.float32)
        return cv2.compareHist(enc1_np, enc2_np, cv2.HISTCMP_CORREL)

import numpy as np
import cv2
import base64

class FaceEncoder:
    def __init__(self):
        pass
    
    def get_simple_encoding(self, face_image):
        try:
            resized = cv2.resize(face_image, (100, 100))
            gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)
            hist = cv2.calcHist([gray], [0], None, [256], [0, 256])
            hist = cv2.normalize(hist, hist).flatten()
            return hist.tolist()
        except Exception as e:
            print(f"Encoding error: {e}")
            return None
    
    def compare_encodings(self, encoding1, encoding2, threshold=0.7):
        if encoding1 is None or encoding2 is None:
            return False
        encoding1 = np.array(encoding1)
        encoding2 = np.array(encoding2)
        similarity = cv2.compareHist(encoding1, encoding2, cv2.HISTCMP_CORREL)
        return similarity > threshold
    
    def encode_to_base64(self, image):
        _, buffer = cv2.imencode('.jpg', image)
        return base64.b64encode(buffer).decode('utf-8')
    
    def decode_from_base64(self, base64_string):
        img_data = base64.b64decode(base64_string)
        nparr = np.frombuffer(img_data, np.uint8)
        return cv2.imdecode(nparr, cv2.IMREAD_COLOR)

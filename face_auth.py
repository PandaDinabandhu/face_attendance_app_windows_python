"""
Face authentication. Admin login and encoding logic preserved.
Recognition threshold 0.48 is preserved.
"""
import logging
import pickle
import cv2
import face_recognition

from config import FACE_RECOGNITION_THRESHOLD
from database import get_cursor

logger = logging.getLogger(__name__)


def admin_face_login():
    """
    Admin face login. Opens OpenCV window; returns True if face matches, False otherwise.
    Threshold 0.48 preserved from original.
    """
    cursor = get_cursor()
    cursor.execute("SELECT face_encoding FROM admins LIMIT 1")
    row = cursor.fetchone()
    if not row:
        logger.warning("Admin not registered")
        return False

    admin_encoding = pickle.loads(row[0])
    cap = cv2.VideoCapture(0)

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                continue
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            encs = face_recognition.face_encodings(rgb)

            cv2.imshow("Admin Face Login (Press Q)", frame)

            if len(encs) == 1:
                dist = face_recognition.face_distance([admin_encoding], encs[0])[0]
                if dist <= FACE_RECOGNITION_THRESHOLD:
                    logger.info("Admin face recognized")
                    return True

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
        return False
    finally:
        cap.release()
        cv2.destroyAllWindows()

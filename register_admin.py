import cv2
import face_recognition
import mysql.connector
import pickle

# Database connection
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="face_attendance"
)
cursor = db.cursor()

print("Press 'S' to capture admin face")

cap = cv2.VideoCapture(0)

admin_encoding = None

while True:
    ret, frame = cap.read()
    if not ret:
        continue

    cv2.imshow("Admin Registration", frame)

    key = cv2.waitKey(1) & 0xFF

    if key == ord('s'):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        locations = face_recognition.face_locations(rgb)
        encodings = face_recognition.face_encodings(rgb, locations)

        if len(encodings) != 1:
            print("❌ Ensure exactly ONE face is visible")
            continue

        admin_encoding = encodings[0]
        break

    elif key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

if admin_encoding is None:
    print("❌ Admin face not captured")
    exit()

# Convert encoding to binary
encoding_blob = pickle.dumps(admin_encoding)

# Clear old admin (important)
cursor.execute("DELETE FROM admins")

# Insert new admin
cursor.execute(
    "INSERT INTO admins (face_encoding) VALUES (%s)",
    (encoding_blob,)
)

db.commit()   # 🔥 THIS WAS THE MISSING PART

print("✅ Admin face registered successfully")


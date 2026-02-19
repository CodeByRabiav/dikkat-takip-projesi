import cv2
import mediapipe as mp
import math
import time
import requests  # API isteği için

mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    static_image_mode=False,
    max_num_faces=1,
    refine_landmarks=False,  # True yerine False yapın
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)


def euclidean_dist(a, b):
    return math.sqrt((a.x - b.x)**2 + (a.y - b.y)**2)

def calculate_ear(landmarks):
    top1 = landmarks[159]
    bottom1 = landmarks[145]
    top2 = landmarks[160]
    bottom2 = landmarks[144]
    left = landmarks[33]
    right = landmarks[133]
    vertical1 = euclidean_dist(top1, bottom1)
    vertical2 = euclidean_dist(top2, bottom2)
    horizontal = euclidean_dist(left, right)
    return (vertical1 + vertical2) / (2.0 * horizontal)

def get_gaze_direction(landmarks):
    left_corner = landmarks[33]
    right_corner = landmarks[133]
    if len(landmarks) > 468:
        iris = landmarks[468]
    else:
        return "Unknown"
    
    eye_width = euclidean_dist(left_corner, right_corner)
    iris_dist = euclidean_dist(left_corner, iris)
    ratio = iris_dist / eye_width

    if ratio < 0.35:
        return "Left"
    elif ratio > 0.65:
        return "Right"
    else:
        return "Center"

cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Kamera açılamadı!")
    exit()

blink_count = 0
blink_detected = False
last_api_send_time = time.time()

API_URL = "http://127.0.0.1:5000/api/attention/log"

while True:
    ret, frame = cap.read()
    if not ret:
        print("Görüntü alınamadı!")
        break

    h, w, _ = frame.shape
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb_frame)

    face_present = False
    eye_status = "Unknown"
    gaze = "Unknown"
    attention = 0

    if results.multi_face_landmarks:
        face_present = True
        for face_landmarks in results.multi_face_landmarks:
            landmarks = face_landmarks.landmark
            ear = calculate_ear(landmarks)
            gaze = get_gaze_direction(landmarks)

            if ear < 0.25:
                eye_status = "Closed"
                if not blink_detected:
                    blink_count += 1
                    blink_detected = True
            else:
                eye_status = "Open"
                blink_detected = False

            for id in [33, 133, 159, 145, 160, 144]:
                lm = landmarks[id]
                x, y = int(lm.x * w), int(lm.y * h)
                cv2.circle(frame, (x, y), 2, (0, 255, 0), -1)
    else:
        blink_detected = False

    if face_present and eye_status == "Open" and gaze == "Center":
        attention = 1
    else:
        attention = 0

    cv2.putText(frame, f'Blink Count: {blink_count}', (30, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
    cv2.putText(frame, f'Face: {"Yes" if face_present else "No"}', (30, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
    cv2.putText(frame, f'Eyes: {eye_status}', (30, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
    cv2.putText(frame, f'Gaze: {gaze}', (30, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (100, 255, 100), 2)

    cv2.imshow("Dikkat Takip Dashboard", frame)

    if time.time() - last_api_send_time > 1:
        data = {
            "blink_count": blink_count,
            "attention": attention,
            "eye_status": eye_status,
            "gaze": gaze
        }
        try:
            response = requests.post(API_URL, json=data)
            if response.status_code == 201:
                print("Veri API'ye gönderildi.")
            else:
                print("API Hatası:", response.text)
        except Exception as e:
            print("API bağlantı hatası:", e)
        last_api_send_time = time.time()

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

import cv2
import mediapipe as mp
import time

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

tip_ids = [4, 8, 12, 16, 20]  # Thumb, Index, Middle, Ring, Little

def count_fingers(hand_landmarks):
    fingers = []

    # Thumb
    if hand_landmarks.landmark[tip_ids[0]].x < hand_landmarks.landmark[tip_ids[0] - 2].x:
        fingers.append(1)
    else:
        fingers.append(0)

    # Other 4 fingers
    for i in range(1, 5):
        if hand_landmarks.landmark[tip_ids[i]].y < hand_landmarks.landmark[tip_ids[i] - 2].y:
            fingers.append(1)
        else:
            fingers.append(0)

    return fingers.count(1)  # return number of fingers up


def detect_gesture(fingers_up):
    # Gesture logic
    if fingers_up == 0:
        return "FIST ✊"
    elif fingers_up == 5:
        return "STOP ✋"
    elif fingers_up == 1:
        return "ONE ☝️"
    elif fingers_up == 2:
        return "TWO ✌️"
    elif fingers_up == 3:
        return "THREE 🤟"
    elif fingers_up == 4:
        return "FOUR 🖐️"
    elif fingers_up == 1:  # special case for thumb up
        return "THUMBS UP 👍"
    else:
        return "UNKNOWN"


p_time = 0

print("Starting Hand Tracking with Finger Count & Gestures...")

while True:
    success, img = cap.read()
    img = cv2.flip(img, 1)
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    if results.multi_hand_landmarks:
        for hand_lms in results.multi_hand_landmarks:

            mp_draw.draw_landmarks(img, hand_lms, mp_hands.HAND_CONNECTIONS)

            # Count fingers
            fingers_up = count_fingers(hand_lms)

            # Gesture recognition
            gesture = detect_gesture(fingers_up)

            cv2.putText(img, f'Fingers: {fingers_up}', (10, 70),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            cv2.putText(img, f'Gesture: {gesture}', (10, 120),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 200, 255), 2)

    # FPS
    c_time = time.time()
    fps = 1 / (c_time - p_time) if c_time != p_time else 0
    p_time = c_time

    cv2.putText(img, f'FPS: {int(fps)}', (450, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)

    cv2.imshow("Hand Tracking", img)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

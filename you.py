import cv2
import mediapipe as mp
import serial
import time

arduino = serial.Serial('COM3', 9600)
time.sleep(2)

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

TIP = 8
JOINT = 6

while True:
    success, img = cap.read()
    if not success:
        break

    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(imgRGB)

    hand_up = False

    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            lmList = []
            h, w, _ = img.shape

            for lm in handLms.landmark:
                lmList.append((int(lm.x * w), int(lm.y * h)))

            if lmList[TIP][1] < lmList[JOINT][1]:
                hand_up = True

            mp_draw.draw_landmarks(img, handLms, mp_hands.HAND_CONNECTIONS)

    if hand_up:
        arduino.write(b'1')
        cv2.putText(img, "HAND UP - LED ON", (20, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)
    else:
        arduino.write(b'0')
        cv2.putText(img, "HAND DOWN - LED OFF", (20, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 2)

    cv2.imshow("Hand Up LED Control", img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

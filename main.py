import cv2
import mediapipe as mp
import time
import pygame

# Alarm setup
pygame.mixer.init()
pygame.mixer.music.load("alarm.mp3")

def play_alarm():
    if not pygame.mixer.music.get_busy():
        pygame.mixer.music.play(-1)  # loop forever

def stop_alarm():
    pygame.mixer.music.stop()

# MediaPipe setup
mp_face_mesh = mp.solutions.face_mesh

face_mesh = mp_face_mesh.FaceMesh(
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

cap = cv2.VideoCapture(0)

start_time = time.time()
bad_posture_start = None
alarm_played = False

while True:
    ret, frame = cap.read()

    if not ret:
        break

    frame = cv2.flip(frame, 1)

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb)

    elapsed = int(time.time() - start_time)

    cv2.putText(
        frame,
        f"Screen Time: {elapsed}s",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),
        2
    )

    if results.multi_face_landmarks:

        for face_landmarks in results.multi_face_landmarks:

            h, w, _ = frame.shape

            nose = face_landmarks.landmark[1]
            chin = face_landmarks.landmark[152]

            nose_x = int(nose.x * w)
            nose_y = int(nose.y * h)

            chin_x = int(chin.x * w)
            chin_y = int(chin.y * h)

            cv2.circle(frame, (nose_x, nose_y), 5, (0, 0, 255), -1)
            cv2.circle(frame, (chin_x, chin_y), 5, (255, 0, 0), -1)

            # Adjust if needed
            head_down = nose_y > h * 0.70

            if head_down:

                cv2.putText(
                    frame,
                    "BAD POSTURE!",
                    (20, 90),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 0, 255),
                    3
                )

                if bad_posture_start is None:
                    bad_posture_start = time.time()

                posture_time = time.time() - bad_posture_start

                cv2.putText(
                    frame,
                    f"Posture Time: {int(posture_time)}s",
                    (20, 190),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 255, 255),
                    2
                )

                if posture_time > 5:

                    cv2.putText(
                        frame,
                        "TAKE A BREAK!",
                        (20, 140),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        (0, 0, 255),
                        3
                    )

                    if not alarm_played:
                        print("ALARM TRIGGERED")
                        play_alarm()
                        alarm_played = True

            else:
                bad_posture_start = None

                if alarm_played:
                    stop_alarm()

                alarm_played = False

    cv2.imshow("Doomscrolling Detector", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
stop_alarm()
cv2.destroyAllWindows()
import cv2
import dlib
import imutils
from imutils import face_utils
from scipy.spatial import distance as dist
import pygame
import time
import datetime
import os
import sys
import csv
username=sys.argv[1]
password=sys.argv[2]
predictor_path="shape_predictor_68_face_landmarks.dat"
alarm_path="alarm1.wav"
if not os.path.isfile(predictor_path):
    print(f"[ERROR] landmark predictor not found at{predictor_path}")
    exit()
if not os.path.isfile(alarm_path):
    print(f"[WARNING] alarm sound file {alarm_path} is missing ")
cap=cv2.VideoCapture(0)
if not cap.isOpened():
    print("ERROR :could not access the  computer camera ")
    exit()


def log_alert(reason):
    with open("drowsiness_log.txt","a")as f:
             t=datetime.datetime.now().strftime( "%d-%m-%Y  %H:%M:%S")
             f.write(f"{t}:{reason}\n")

# Initialize Pygame for the alarm sound
pygame.mixer.init()
alarm_sound = "alarm1.wav" # Ensure you have a short wav file in the same folder

def sound_alarm():
    if not pygame.mixer.music.get_busy():
        pygame.mixer.music.load(alarm_sound)
        pygame.mixer.music.play(-1)

def stop_alarm():
    pygame.mixer.music.stop()

def eye_aspect_ratio(eye):
    # Compute the euclidean distances between the two sets of
    # vertical eye landmarks (x, y)-coordinates
    A = dist.euclidean(eye[1], eye[5])
    B = dist.euclidean(eye[2], eye[4])
    # Compute the euclidean distance between the horizontal
    # eye landmark (x, y)-coordinates
    C = dist.euclidean(eye[0], eye[3])
    # Compute the eye aspect ratio
    ear = (A + B) / (2.0 * C)
    return ear

# Thresholds
EYE_AR_THRESH = 0.23
EYE_AR_CONSEC_FRAMES = 20 # Minimum frames for eyes closed or head tilted/down
COUNTER = 0
ALARM_ON = False

# Initialize dlib's face detector and facial landmark predictor
print("[INFO] loading facial landmark predictor...")
detector = dlib.get_frontal_face_detector()
predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")

# Grab the indexes of the facial landmarks for the left and right eye
(lStart, lEnd) = face_utils.FACIAL_LANDMARKS_IDXS["left_eye"]
(rStart, rEnd) = face_utils.FACIAL_LANDMARKS_IDXS["right_eye"]

# Start video stream
print("[INFO] starting video stream...")
cap = cv2.VideoCapture(0)
clicked=False
window_name="driver drowsiness ditection"
def mouse_click(event,x,y,flags,paaram):
    global clicked
    if event == cv2.EVENT_LBUTTONDOWN:
        print(x,y)
        if 500<=x<=700 and 10<=y<=80:
            clicked=True
        


cv2.namedWindow(window_name)
cv2.setMouseCallback(window_name,mouse_click)
while True:
    ret, frame = cap.read()
    if not ret:
        break
    if clicked:
        break
        
    
    #convert gray scale for dlib face detector
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    rects = detector(gray, 0)

    # If no face is detected (could mean head is tilted too far down/away)
    if len(rects) == 0:
        COUNTER += 1
        if COUNTER >= EYE_AR_CONSEC_FRAMES:
            if not ALARM_ON:
                ALARM_ON = True
                sound_alarm()
            cv2.putText(frame, "DROWSINESS ALERT! (Head Down/Away)", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
    else:
        for rect in rects:
            shape = predictor(gray, rect)
            shape = face_utils.shape_to_np(shape)
            for(x,y) in shape:
                cv2.circle(frame,(x,y),1,(0,0,255),-1)

            leftEye = shape[lStart:lEnd]
            rightEye = shape[rStart:rEnd]
            leftEAR = eye_aspect_ratio(leftEye)
            rightEAR = eye_aspect_ratio(rightEye)

            # Average the eye aspect ratio together for both eyes
            ear = (leftEAR + rightEAR) / 2.0
            jawline=shape[1:16]
            jawlineHull=cv2.convexHull(jawline)
            cv2.drawContours(frame,[jawlineHull],-1,(0,255,0),1)
            leftEyebrow=shape[17:22]
            rightEyebrow=shape[22:27]
            cv2.polylines(frame,[leftEyebrow],False,(0,255,255),1)
            cv2.polylines(frame,[rightEyebrow],False,(0,255,255),1)

            # Draw contours for visualization
            leftEyeHull = cv2.convexHull(leftEye)
            rightEyeHull = cv2.convexHull(rightEye)
            cv2.drawContours(frame, [leftEyeHull], -1, (0, 255, 0), 1)
            cv2.drawContours(frame, [rightEyeHull], -1, (0, 255, 0), 1)

            # Check for closed eyes or extreme head tilt (which lowers EAR)
            if ear < EYE_AR_THRESH:
                COUNTER += 1
                if COUNTER >= EYE_AR_CONSEC_FRAMES:
                    if not ALARM_ON:
                        log_alert("eyes closed/head tilt")
                        timestamp=datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                        user_folder=os.path.join(f"screenshots",username)
                        if not os.path.exists(user_folder):
                            os.makedirs(user_folder)
                        filename=f"{user_folder}/drowsy_{timestamp}.jpg"
                        cv2.imwrite(filename,frame)
                        date_now=datetime.datetime.now().strftime("%d-%m-%Y")
                        time_now=datetime.datetime.now().strftime("%H:%M:%S")
                        reason="drowsiness"
                        with open("drowsiness_report.csv","a",newline="")as file:
                            writer=csv.writer(file)
                            writer.writerow([username,password,date_now,time_now,reason])
                        ALARM_ON = True
                    
                        sound_alarm()
                    cv2.putText(frame, "DROWSINESS ALERT!", (10, 30),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            else:
                COUNTER = 0
                ALARM_ON = False
                stop_alarm()

          #  cv2.putText(frame, f"EAR: {ear:.2f}", (300, 30),
                    #    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.rectangle(frame,(0,0),(450,40),(0,0,0),-1)
            status="MONITORING"
            status_color=(0,255,0)
            if ALARM_ON:
                status="Alarm ACTIVE"
                status_color=(0,0,255)
            cv2.putText(frame,f"STATUS:{status}",(10,25),cv2.FONT_HERSHEY_SIMPLEX,0.6,status_color,2)
            cv2.putText(frame, f"EAR: {ear:.2f}", (300, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    bar_width=int((COUNTER/EYE_AR_CONSEC_FRAMES)*200)
    cv2.rectangle(frame,(10,400),(210,430),(255,255,255),2)
    if COUNTER >0:
        color=(0,255 - int(bar_width*1.2),int(bar_width*1.2))
        cv2.rectangle(frame,(10,400),(10+bar_width,430),color,-1)
        cv2.putText(frame,"drowsiness meter",(10,390),cv2.FONT_HERSHEY_SIMPLEX,0.5,(255,255,255),1)
    cv2.rectangle(frame,(500,10),(630,50),(0,0,255),-1)
    cv2.putText(frame,"PRESS Q",(520,40),cv2.FONT_HERSHEY_SIMPLEX,0.7,(255,255,255),2)    
    cv2.imshow(window_name,frame)
    key=cv2.waitKey(1)&0xFF
    if key==ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
stop_alarm()

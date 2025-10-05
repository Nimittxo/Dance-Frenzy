import cv2
import mediapipe as mp
import numpy as np
import json
import argparse
import os

mp_drawing = mp.solutions.drawing_utils


def calculate_angle(a, b, c):
    """Calculates the angle between three points."""
    a = np.array(a)
    b = np.array(b)
    c = np.array(c)
    radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
    angle = np.abs(radians * 180.0 / np.pi)
    if angle > 180.0:
        angle = 360 - angle
    return angle

def classify_pose(landmarks):
    """Classifies the current pose based on landmark angles."""
    detected_poses = []
    mp_pose = mp.solutions.pose

    left_shoulder = [landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].x, landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].y]
    left_elbow = [landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].x, landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].y]
    left_wrist = [landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].x, landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].y]
    right_shoulder = [landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].x, landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].y]
    right_elbow = [landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW.value].x, landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW.value].y]
    right_wrist = [landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value].x, landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value].y]
    
    left_elbow_angle = calculate_angle(left_shoulder, left_elbow, left_wrist)
    right_elbow_angle = calculate_angle(right_shoulder, right_elbow, right_wrist)
    
    if left_elbow_angle > 160 and right_elbow_angle > 160:
        detected_poses.append("T-Pose")

    if landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].y < landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].y and \
       landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value].y < landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].y:
        detected_poses.append("Arms Up")

    return detected_poses

def process_video(video_path):
    """
    Processes a video file to detect poses, visualize them, and return a summary.
    """
    mp_pose = mp.solutions.pose
    pose = mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5)

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Error: Could not open video file at {video_path}")
        return None

    frame_count = 0
    detected_poses_summary = {}

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image.flags.writeable = False
        results = pose.process(image)
        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        
        try:
            landmarks = results.pose_landmarks.landmark
            poses_in_frame = classify_pose(landmarks)
            if poses_in_frame:
                detected_poses_summary[f"frame_{frame_count}"] = poses_in_frame
        except AttributeError:
            pass
            
        if results.pose_landmarks:
            mp_drawing.draw_landmarks(
                image,  
                results.pose_landmarks,  
                mp_pose.POSE_CONNECTIONS, 
                mp_drawing.DrawingSpec(color=(245, 117, 66), thickness=2, circle_radius=2),
                mp_drawing.DrawingSpec(color=(245, 66, 230), thickness=2, circle_radius=2)
            )

        cv2.imshow('Dance Frenzy Analysis', image)

        if cv2.waitKey(10) & 0xFF == ord('q'):
            break
            
        frame_count += 1

    cap.release()
    cv2.destroyAllWindows()
    pose.close()

    return detected_poses_summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Analyze a dance video for body poses.')
    parser.add_argument('video_file', type=str, help='The path to the video file to analyze.')
    
    args = parser.parse_args()
    
    video_path = args.video_file
    
    if not os.path.exists(video_path):
        print(f"Error: The file '{video_path}' does not exist.")
    else:
        print(f"Analyzing video: {video_path}...")
        analysis_result = process_video(video_path)
        
        if analysis_result:
            output_filename = f"{os.path.splitext(os.path.basename(video_path))[0]}_analysis_old.json"
            with open(output_filename, 'w') as f:
                json.dump(analysis_result, f, indent=4)
            print(f"Analysis complete! Results saved to {output_filename}")
        else:
            print("Analysis failed.")
import unittest
import numpy as np


class MockLandmark:
    def __init__(self, x, y):
        self.x = x
        self.y= y

class MockPoseLandmarks:
    def __init__(self, landmarks):
        self.landmark = landmarks

from analyze_video import calculate_angle, classify_pose, mp


class TestPoseAnalysis(unittest.TestCase):

    def test_calculate_angle(self):
        a=(0, 1)
        b = (0, 0)
        c = (1, 0)

        angle = calculate_angle(a ,b, c)
        self.assertAlmostEqual(angle, 90.0, places=1, msg="Angle calculation for 90 degrees failed")

        a = (-1, 0)
        b = (0, 0)
        c = (1, 0)

        angle= calculate_angle(a, b, c)
        self.assertAlmostEqual(angle, 180.0, places=1, msg="Angle calculation for 180 degrees failed")
    def test_classify_t_pose(self):

        t_pose_landmarks = [MockLandmark(0, 0)] * 33 
        
        t_pose_landmarks[mp.solutions.pose.PoseLandmark.LEFT_SHOULDER.value] = MockLandmark(x=0.8, y=0.4)
        t_pose_landmarks[mp.solutions.pose.PoseLandmark.LEFT_ELBOW.value] = MockLandmark(x=0.5, y=0.4)
        t_pose_landmarks[mp.solutions.pose.PoseLandmark.LEFT_WRIST.value] = MockLandmark(x=0.2, y=0.4)
 
        t_pose_landmarks[mp.solutions.pose.PoseLandmark.RIGHT_SHOULDER.value] = MockLandmark(x=-0.8, y=0.4)
        t_pose_landmarks[mp.solutions.pose.PoseLandmark.RIGHT_ELBOW.value] = MockLandmark(x=-0.5, y=0.4)
        t_pose_landmarks[mp.solutions.pose.PoseLandmark.RIGHT_WRIST.value] = MockLandmark(x=-0.2, y=0.4)

        t_pose_landmarks[mp.solutions.pose.PoseLandmark.LEFT_WRIST.value].y = 0.5
        t_pose_landmarks[mp.solutions.pose.PoseLandmark.RIGHT_WRIST.value].y = 0.5


        detected_poses = classify_pose(t_pose_landmarks)
        self.assertIn("T-Pose", detected_poses, msg="T-Pose was not detected correctly")
        self.assertNotIn("Arms Up", detected_poses, msg="Arms Up was incorrectly detected")

if __name__ == '__main__':
    unittest.main()

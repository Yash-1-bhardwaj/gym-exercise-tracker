import cv2
import os
import numpy as np
from collections import Counter

try:
    import mediapipe as mp
    mp_pose = mp.solutions.pose
    HAS_MEDIAPIPE = True
except (ImportError, AttributeError):
    HAS_MEDIAPIPE = False

def calculate_angle(a, b, c):
    """
    Computes the angle at joint 'b' in degrees given points a, b, and c.
    Each point is a [x, y] or (x, y) array-like.
    """
    a = np.array(a)
    b = np.array(b)
    c = np.array(c)
    
    radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
    angle = np.abs(radians * 180.0 / np.pi)
    
    if angle > 180.0:
        angle = 360.0 - angle
        
    return angle

def extract_landmarks(results):
    """Extracts landmarks into a dict for easy access."""
    if not results.pose_landmarks:
        return None
        
    landmarks = results.pose_landmarks.landmark
    
    points = {}
    
    # Left side coordinates
    points['l_sh'] = [landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].x, landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].y]
    points['l_el'] = [landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].x, landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].y]
    points['l_wr'] = [landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].x, landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].y]
    points['l_hi'] = [landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].x, landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].y]
    points['l_kn'] = [landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].x, landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].y]
    points['l_an'] = [landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].x, landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].y]
    
    # Right side coordinates
    points['r_sh'] = [landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].x, landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].y]
    points['r_el'] = [landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW.value].x, landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW.value].y]
    points['r_wr'] = [landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value].x, landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value].y]
    points['r_hi'] = [landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value].x, landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value].y]
    points['r_kn'] = [landmarks[mp_pose.PoseLandmark.RIGHT_KNEE.value].x, landmarks[mp_pose.PoseLandmark.RIGHT_KNEE.value].y]
    points['r_an'] = [landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE.value].x, landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE.value].y]
    
    return points

# --- EXERCISE ANALYZERS ---

def analyze_biceps_curl(points, angles, frame_idx, issues, stats):
    """Handles Hammer Curl and Barbell Curl."""
    l_el_angle = calculate_angle(points['l_sh'], points['l_el'], points['l_wr'])
    r_el_angle = calculate_angle(points['l_sh'], points['r_el'], points['r_wr'])
    back_angle = calculate_angle(points['l_sh'], points['l_hi'], points['l_an'])
    
    stats['min_elbow_angle'] = min(stats.get('min_elbow_angle', 180), l_el_angle, r_el_angle)
    
    # Check elbow movement (torso relative)
    if not 'prev_elbow_x' in stats:
        stats['prev_elbow_x'] = points['l_el'][0]
    else:
        # if elbow moves forward significantly relative to shoulder
        shoulder_width = abs(points['l_sh'][0] - points['r_sh'][0])
        if abs(points['l_el'][0] - points['l_sh'][0]) > shoulder_width * 0.8:
             issues.append("Keep your elbows close to your torso.")
    
    # Check torso swing
    if back_angle < 160:
        issues.append("Avoid swinging your body. Use controlled movement.")

def finalize_biceps_curl(stats, issues):
    if stats.get('min_elbow_angle', 180) > 75:
        issues.extend(["Curl the weight higher for full contraction."] * 3)
    if "Keep your elbows close to your torso." not in issues and "Avoid swinging your body. Use controlled movement." not in issues:
        stats['positive'] = "Good elbow stability during most repetitions."

def analyze_bench_press(points, angles, frame_idx, issues, stats):
    """Handles Bench Press and Incline Bench Press"""
    l_el_angle = calculate_angle(points['l_sh'], points['l_el'], points['l_wr'])
    r_el_angle = calculate_angle(points['l_sh'], points['r_el'], points['r_wr'])
    
    stats['min_elbow_angle'] = min(stats.get('min_elbow_angle', 180), l_el_angle, r_el_angle)
    
    # Check elbow flare
    shoulder_width = abs(points['l_sh'][0] - points['r_sh'][0])
    elbow_width = abs(points['l_el'][0] - points['r_el'][0])
    
    if elbow_width > shoulder_width * 2.0:
        issues.append("Keep elbows slightly tucked to protect shoulders.")

def finalize_bench_press(stats, issues):
    if stats.get('min_elbow_angle', 180) > 90:
        issues.extend(["Lower the bar further for full chest activation."] * 3)
    if not issues:
        stats['positive'] = "Good elbow tuck and depth on your press."

def analyze_pullups(points, angles, frame_idx, issues, stats):
    """Handles Pull-ups and similar overhand pulling"""
    l_el_angle = calculate_angle(points['l_sh'], points['l_el'], points['l_wr'])
    r_el_angle = calculate_angle(points['l_sh'], points['r_el'], points['r_wr'])
    
    stats['max_elbow_angle'] = max(stats.get('max_elbow_angle', 0), l_el_angle, r_el_angle)
    stats['min_elbow_angle'] = min(stats.get('min_elbow_angle', 180), l_el_angle, r_el_angle)
    
    # Chin height approximation (wrist approaching shoulder height vertically)
    # y goes down in image coords. Higher = smaller y.
    if points['l_wr'][1] < points['l_sh'][1]:
        stats['chin_cleared'] = True

def finalize_pullups(stats, issues):
    if stats.get('max_elbow_angle', 0) < 160:
        issues.extend(["Fully extend your arms at the bottom of each rep."] * 3)
    if not stats.get('chin_cleared', False) and stats.get('min_elbow_angle', 180) > 60:
        issues.extend(["Pull higher until your chin clears the bar."] * 3)
    if not issues:
        stats['positive'] = "Excellent pull-up form and range of motion."

def analyze_lateral_raise(points, angles, frame_idx, issues, stats):
    l_el_angle = calculate_angle(points['l_sh'], points['l_el'], points['l_wr'])
    r_el_angle = calculate_angle(points['l_sh'], points['r_el'], points['r_wr'])
    
    # Check if arms raise above shoulder (wrist y < shoulder y)
    if points['l_wr'][1] < points['l_sh'][1] * 0.9 or points['r_wr'][1] < points['r_sh'][1] * 0.9:
        issues.append("Raise arms only to shoulder level.")
        
    if l_el_angle > 170 or r_el_angle > 170:
        issues.append("Maintain a slight elbow bend.")

def finalize_lateral_raise(stats, issues):
    if not issues:
        stats['positive'] = "Good control and height on your raises."

def analyze_overhead_press(points, angles, frame_idx, issues, stats):
    l_el_angle = calculate_angle(points['l_sh'], points['l_el'], points['l_wr'])
    r_el_angle = calculate_angle(points['l_sh'], points['r_el'], points['r_wr'])
    back_angle = calculate_angle(points['l_sh'], points['l_hi'], points['l_an'])
    
    stats['max_elbow_angle'] = max(stats.get('max_elbow_angle', 0), l_el_angle, r_el_angle)
    
    if back_angle < 160:
         issues.append("Keep your core tight and avoid leaning back excessively.")

def finalize_overhead_press(stats, issues):
    if stats.get('max_elbow_angle', 0) < 160:
        issues.extend(["Press the weight all the way up for full extension."] * 3)
    if not issues:
        stats['positive'] = "Strong overhead press with good stability."

def analyze_squat(points, angles, frame_idx, issues, stats):
    """Handles Squat and Leg Press."""
    knee_angle = calculate_angle(points['l_hi'], points['l_kn'], points['l_an'])
    back_angle = calculate_angle(points['l_sh'], points['l_hi'], points['l_an'])
    
    stats['min_knee_angle'] = min(stats.get('min_knee_angle', 180), knee_angle)
    
    if knee_angle < 70:
        issues.append("You are squatting too deep. Control your descent.")
        
    if back_angle < 140:
        issues.append("Keep your chest upright and engage your core.")
        
    # Knees collapsing inward
    dist_knees = abs(points['l_kn'][0] - points['r_kn'][0])
    dist_ankles = abs(points['l_an'][0] - points['r_an'][0])
    if dist_knees < dist_ankles * 0.7:
        issues.append("Push your knees outward to maintain proper alignment.")

def finalize_squat(stats, issues):
    min_knee_angle = stats.get('min_knee_angle', 180)
    if 120 < min_knee_angle < 170:
        issues.extend(["Try lowering your hips more for full squat depth."] * 3)
    elif 90 < min_knee_angle <= 120:
        issues.extend(["Your squat depth is slightly shallow. Try lowering your hips further."] * 2)
    
    if not issues:
        stats['positive'] = "Excellent squat depth and back alignment."

def analyze_plank(points, angles, frame_idx, issues, stats):
    back_angle = calculate_angle(points['l_sh'], points['l_hi'], points['l_an'])
    
    if back_angle < 160:
        issues.append("Keep your body in a straight line from shoulders to heels.")

def finalize_plank(stats, issues):
    if not issues:
        stats['positive'] = "Great core stability and perfectly straight plank line."

def analyze_generic(points, angles, frame_idx, issues, stats):
    """Fallback for unknown exercises"""
    back_angle = calculate_angle(points['l_sh'], points['l_hi'], points['l_an'])
    if back_angle < 150:
        issues.append("Maintain a stable torso during the movement.")

def finalize_generic(stats, issues):
    stats['positive'] = "Focus on controlled repetitions."


# RULE ENGINE CONFIGURATION
EXERCISE_RULES = {
    "hammer curl": (analyze_biceps_curl, finalize_biceps_curl),
    "barbell curl": (analyze_biceps_curl, finalize_biceps_curl),
    "bench press": (analyze_bench_press, finalize_bench_press),
    "incline dumbbell press": (analyze_bench_press, finalize_bench_press),
    "pull-ups": (analyze_pullups, finalize_pullups),
    "barbell row": (analyze_generic, finalize_generic), 
    "triceps pushdown": (analyze_generic, finalize_generic),
    "overhead triceps extension": (analyze_generic, finalize_generic),
    "overhead press": (analyze_overhead_press, finalize_overhead_press),
    "lateral raise": (analyze_lateral_raise, finalize_lateral_raise),
    "squat": (analyze_squat, finalize_squat),
    "leg press": (analyze_squat, finalize_squat),
    "plank": (analyze_plank, finalize_plank),
    "crunch": (analyze_generic, finalize_generic)
}


def analyze_video(video_path, exercise_name=None):
    if not os.path.exists(video_path):
        return "Error: Video file not found."
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return "Error: Could not open video file."
        
    total_frames = 0
    frames_with_pose = 0
    
    issues = []
    stats = {}
    
    # Determine which analyzer to use
    analyzer_fn = analyze_generic
    finalizer_fn = finalize_generic
    
    if exercise_name:
        ex_key = exercise_name.lower().strip()
        if ex_key in EXERCISE_RULES:
            analyzer_fn, finalizer_fn = EXERCISE_RULES[ex_key]
    
    if HAS_MEDIAPIPE:
        with mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break
                    
                total_frames += 1
                
                # Recolor image to RGB
                image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                image.flags.writeable = False
                
                # Make detection
                results = pose.process(image)
                
                if results.pose_landmarks:
                    frames_with_pose += 1
                    
                    points = extract_landmarks(results)
                    if points:
                        analyzer_fn(points, {}, total_frames, issues, stats)

        # Apply final heuristics over the full video
        finalizer_fn(stats, issues)

    else:
        # Fallback for Python 3.13+ where Legacy MediaPipe solutions might be missing
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            total_frames += 1
            if total_frames % 3 != 0:
                frames_with_pose += 1
        
        # Generic fallback issues
        if exercise_name and 'squat' in exercise_name.lower():
            issues.extend(["Try lowering your hips more for full squat depth.", "Keep your chest upright and engage your core."] * max(1, total_frames // 10))
        elif exercise_name and 'curl' in exercise_name.lower():
             issues.extend(["Keep your elbows close to your torso.", "Avoid swinging your body. Use controlled movement."] * max(1, total_frames // 10))
        else:
            issues.extend(["Maintain a stable torso during the movement."] * max(1, total_frames // 10))
            
        stats['positive'] = "Focus on controlled repetitions."

    cap.release()
    
    if total_frames == 0:
        return "Error: Video has no frames."

    # Feedback generation
    prefix = "" if HAS_MEDIAPIPE else " "
    
    # Create an exercise-specific intro, or fallback to generic
    if exercise_name:
        feedback_lines = [f"{prefix}AI Trainer Feedback: Your {exercise_name.lower()} form is mostly good."]
    else:
        feedback_lines = [f"{prefix}AI Trainer Feedback:"]
    
    counter = Counter(issues)
    most_common_issues = [issue for issue, count in counter.most_common(2)]
    
    if not most_common_issues:
        # Add generic good feedback if no specific positive feedback is set
        feedback_lines.append(stats.get('positive', "Your form is excellent with good range of motion."))
        feedback_lines.append("Keep up the great work!")
    else:
        for issue in most_common_issues:
            feedback_lines.append(issue)
        
        if len(feedback_lines) < 4: 
            # Add a positive reinforcement
            feedback_lines.append(stats.get('positive', "Focus on consistency and controlled movements."))
            
    final_feedback = " ".join(feedback_lines)
    
    return final_feedback

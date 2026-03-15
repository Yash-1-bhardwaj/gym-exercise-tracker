import os
import cv2
import numpy as np

# Create a mock video to test analysis pipeline without real files
def create_mock_video(filepath):
    out = cv2.VideoWriter(filepath, cv2.VideoWriter_fourcc(*'mp4v'), 30, (640, 480))
    for i in range(30): # 1 second
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        out.write(frame)
    out.release()
    print(f"Created mock video: {filepath}")

if __name__ == '__main__':
    from app.ai import analyze_video
    
    video_path = "mock_test.mp4"
    if not os.path.exists(video_path):
        create_mock_video(video_path)
        
    print("-- Testing Backward Compatibility (No Name) --")
    fb1 = analyze_video(video_path)
    print(fb1)
    
    print("\n-- Testing Hammer Curl --")
    fb2 = analyze_video(video_path, "Hammer Curl")
    print(fb2)
    
    print("\n-- Testing Barbell Curl --")
    fb3 = analyze_video(video_path, "barbell curl")
    print(fb3)
    
    print("\n-- Testing Bench Press --")
    fb4 = analyze_video(video_path, "Bench Press")
    print(fb4)
    
    print("\n-- Testing Squat --")
    fb5 = analyze_video(video_path, "Squat")
    print(fb5)

    print("\n-- Testing Plank --")
    fb6 = analyze_video(video_path, "Plank")
    print(fb6)
    
    print("\n-- Testing Unknown Exercise --")
    fb7 = analyze_video(video_path, "Biceps Extensions 3000")
    print(fb7)
    
    if os.path.exists(video_path):
        os.remove(video_path)

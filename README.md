# 🏋️ AI Gym Exercise Tracker

An AI-powered Gym Exercise Tracker built with **Flask**, **SQLite**, **OpenCV**, and **MediaPipe** that helps users log workouts, monitor progress, and receive AI-based feedback on exercise form through uploaded workout videos.

---

## 📌 Features

### 🔐 User Authentication
- User Registration & Login
- Secure password hashing
- Session management using Flask-Login
- Profile completion for personalized fitness tracking

### 💪 Workout Management
- Create daily workout sessions
- Log exercises with:
  - Sets
  - Repetitions
  - Weight
- Choose from predefined exercises or add custom exercises
- View complete workout history

### 📅 Dashboard
- Workout calendar
- Workout streak tracking
- Recent workout timeline
- Weekly workout intensity graph
- Progress visualization

### 🤖 AI Exercise Analysis
- Upload workout videos
- Pose estimation using MediaPipe
- Computer Vision-based movement analysis
- AI-generated exercise feedback
- Stores feedback alongside workout history

### 📈 Analytics
- Weekly intensity chart
- Calendar-based workout tracking
- Historical workout records
- Personal profile statistics

---

# 🖥️ Tech Stack

## Backend
- Flask
- Flask-SQLAlchemy
- Flask-Login
- Flask-WTF
- SQLite

## Frontend
- HTML5
- CSS3
- Bootstrap
- JavaScript
- Jinja2 Templates
- Chart.js
- FullCalendar

## AI & Computer Vision
- OpenCV
- MediaPipe
- NumPy

---

# 📂 Project Structure

```
gym-exercise-tracker/
│
├── app/
│   ├── templates/
│   ├── static/
│   ├── __init__.py
│   ├── main.py
│   ├── auth.py
│   ├── models.py
│   ├── forms.py
│   └── ai.py
│
├── instance/
│   └── app.db
│
├── uploads/
│
├── requirements.txt
├── run.py
├── seed.py
└── migrate_db.py
```

---

# 🗄️ Database Design

## User
Stores user profile information.

| Field | Type |
|---------|------|
| id | Integer |
| username | String |
| email | String |
| password_hash | String |
| gender | String |
| age | Integer |
| weight | Float |
| height | Float |

---

## Workout

Stores workout sessions.

| Field | Type |
|---------|------|
| id | Integer |
| user_id | Integer |
| workout_date | Date |
| muscle_group | String |

---

## Exercise

Contains predefined exercises.

| Field | Type |
|---------|------|
| id | Integer |
| exercise_name | String |
| muscle_group | String |

---

## WorkoutExercise

Stores detailed workout logs.

| Field | Type |
|---------|------|
| id | Integer |
| workout_id | Integer |
| exercise_id | Integer |
| custom_exercise_name | String |
| sets | Integer |
| reps | Integer |
| weight | Float |
| video_path | String |
| ai_feedback | Text |

---

# 🚀 Installation

## Clone Repository

```bash
git clone https://github.com/yourusername/gym-exercise-tracker.git

cd gym-exercise-tracker
```

---

## Create Virtual Environment

Windows

```bash
python -m venv venv

venv\Scripts\activate
```

Linux / Mac

```bash
python3 -m venv venv

source venv/bin/activate
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Seed Database (Optional)

```bash
python seed.py
```

---

## Run Application

```bash
python run.py
```

Open your browser and visit

```
http://127.0.0.1:5000
```

---

# 📊 Application Workflow

```
User Login
      │
      ▼
 Dashboard
      │
      ▼
 Create Workout
      │
      ▼
 Add Exercises
      │
      ▼
 Upload Exercise Video
      │
      ▼
 AI Pose Analysis
      │
      ▼
 Generate Feedback
      │
      ▼
 Save Workout + Feedback
      │
      ▼
 Dashboard Analytics
```

---

# 🎥 AI Video Analysis

The AI module analyzes uploaded workout videos using computer vision techniques.

Pipeline:

1. Upload workout video
2. Extract body landmarks using MediaPipe
3. Analyze body posture
4. Detect movement patterns
5. Generate exercise feedback
6. Store feedback in database

---

# ✨ Smart UI Features

### Instant Video Preview

Users can preview workout videos immediately before uploading using JavaScript's `URL.createObjectURL()`.

### Smart Exercise Selection

The workout form prevents selecting both a predefined exercise and a custom exercise simultaneously, ensuring clean validation and reducing input errors.

---

# 📈 Future Improvements

- Exercise recommendation system
- Personalized workout plans
- Calorie estimation
- Real-time webcam exercise analysis
- AI repetition counting
- Mobile application
- Social fitness challenges
- Cloud database support
- Progress prediction using Machine Learning

---

# 📚 Learning Outcomes

This project demonstrates practical implementation of:

- Full Stack Web Development
- Authentication & Session Management
- Database Design
- RESTful Flask Architecture
- Computer Vision
- Human Pose Estimation
- AI-assisted Fitness Analysis
- Data Visualization
- CRUD Operations
- Responsive UI Design

---

# 👨‍💻 Authors

Developed as an academic project to combine **Web Development**, **Artificial Intelligence**, and **Computer Vision** for intelligent fitness tracking and exercise analysis.
<img width="1910" height="956" alt="Screenshot 2026-07-13 200213" src="https://github.com/user-attachments/assets/451ea13c-a015-4c95-9093-25b94f98ea65" />
<img width="1903" height="973" alt="Screenshot 2026-07-13 200343" src="https://github.com/user-attachments/assets/3f76a115-3aaf-48df-9e12-2f8ea7f93246" />
<img width="1901" height="903" alt="Screenshot 2026-07-13 200543" src="https://github.com/user-attachments/assets/811a5cae-95d9-439c-b894-4d2061298a64" />

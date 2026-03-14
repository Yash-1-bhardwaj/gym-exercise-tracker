# Developer Notes

## 1. Folder Structure

```text
gym exercise tracker/
├── app/
│   ├── templates/          # HTML files (Jinja2 templates)
│   ├── static/             # CSS, JS, and Images
│   ├── __init__.py         # App factory and extensions initialization
│   ├── main.py             # Core routes (dashboard, workout, video)
│   ├── auth.py             # Authentication routes (login, register)
│   ├── models.py           # SQLAlchemy database models
│   ├── forms.py            # Flask-WTF form classes
│   └── ai.py               # AI video analysis logic
├── instance/
│   └── app.db              # SQLite database file
├── uploads/                # Directory for user-uploaded workout videos
├── venv/                   # Python virtual environment
├── requirements.txt        # Project dependencies
├── run.py                  # Entry point to run the application
├── seed.py                 # Script to seed the database with initial data
└── migrate_db.py           # Script for database migrations
```

## 2. Database Schema

| Table | Columns / Datatypes |
|-------|---------------------|
| **User** | `id` (Integer, PK), `username` (String), `email` (String), `password_hash` (String), `gender` (String), `age` (Integer), `weight` (Float), `height` (Float) |
| **Workout** | `id` (Integer, PK), `user_id` (Integer, FK), `workout_date` (Date), `muscle_group` (String) |
| **Exercise** | `id` (Integer, PK), `exercise_name` (String), `muscle_group` (String) |
| **WorkoutExercise** | `id` (Integer, PK), `workout_id` (Integer, FK), `exercise_id` (Integer, FK), `custom_exercise_name` (String), `sets` (Integer), `reps` (Integer), `weight` (Float), `video_path` (String), `ai_feedback` (Text) |

## 3. Route Map

* **`/` or `/index`**: Renders `index.html`. Public landing page for the application.
* **`/login`**: Renders `auth/login.html`. Authenticates users and establishes login sessions.
* **`/register`**: Renders `auth/register.html`. Validates new user data and hashes passwords for database storage.
* **`/logout`**: Clears user session and redirects to index.
* **`/dashboard`**: Renders `dashboard.html`. Calculates user streaks and fetches recent workouts for timelines/metrics.
* **`/log_workout`**: Renders `log_workout.html`. Creates a new `Workout` instance linked to the current user and date.
* **`/workout/<id>`**: Renders `log_workout_exercises.html`. Processes form data to add specific `WorkoutExercise` entries (sets, reps, weight) to a parent workout.
* **`/upload_video/<we_id>`**: Renders `upload_video.html`. Saves local video file, runs computer vision AI analysis on it, and links feedback to the exercise log.
* **`/api/calendar_events`**: Returns JSON data of workout dates. Used to populate the FullCalendar on the dashboard.
* **`/api/weekly_intensity`**: Returns JSON data grouping the last 7 days of exercise intensity for Chart.js rendering.
* **`/uploads/<filename>`**: Resolves path to statically serve user-uploaded video files from the `uploads/` dir.
* **`/complete_profile`**: Renders `complete_profile.html`. Captures physical metrics (weight, height, age) forced upon new user logins.
* **`/profile`**: Renders `profile.html`. View current user settings.
* **`/history`**: Renders `history.html`. Queries all historical workouts and groups them by date for the log view.

## 4. Tricky Frontend Logic

### Instant Video Preview
* **How it works:** In `upload_video.html`, a JavaScript `change` event listener watches the video `<input type="file">`. When a file is selected, `URL.createObjectURL(file)` generates a temporary local blob URL. This string is instantly injected into the `src` attribute of a hidden `<video>` element, simultaneously removing its `.d-none` class. This allows the user to preview their recording seamlessly before initiating the heavy server upload.

### Smart Form Lock (Mutual Exclusion)
* **How it works:** In `log_workout_exercises.html`, JavaScript tracks inputs on both the "Default Exercise" `<select>` dropdown and the "Custom Exercise" `<input type="text">`. 
* **Dropdown Listener:** If a valid pre-defined exercise is selected (not the placeholder index `0`), the script automatically sets `disabled = true` on the custom text input and wipes any partially typed value.
* **Text Input Listener:** If the user begins typing a custom exercise name, the script snaps the dropdown back to its empty placeholder option and disables it entirely. This guarantees the Flask backend does not receive conflicting inputs and simplifies form validation.

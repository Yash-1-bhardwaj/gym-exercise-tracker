from datetime import date
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db, login_manager

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), index=True, unique=True, nullable=False)
    email = db.Column(db.String(120), index=True, unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    
    gender = db.Column(db.String(20), nullable=True)
    age = db.Column(db.Integer, nullable=True)
    weight = db.Column(db.Float, nullable=True)
    height = db.Column(db.Float, nullable=True)
    
    workouts = db.relationship('Workout', backref='author', lazy='dynamic')

    @property
    def bmi(self):
        if self.weight and self.height and self.height > 0:
            return round(self.weight / ((self.height / 100) ** 2), 1)
        return None

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'

@login_manager.user_loader
def load_user(id):
    return db.session.get(User, int(id))

class Workout(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    workout_date = db.Column(db.Date, index=True, default=date.today)
    muscle_group = db.Column(db.String(50), nullable=False)
    exercises = db.relationship('WorkoutExercise', backref='workout', lazy='dynamic')

    def __repr__(self):
        return f'<Workout {self.muscle_group} on {self.workout_date}>'

class Exercise(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    exercise_name = db.Column(db.String(100), nullable=False)
    muscle_group = db.Column(db.String(50), nullable=False)
    
    def __repr__(self):
        return f'<Exercise {self.exercise_name}>'

class WorkoutExercise(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(db.Integer, db.ForeignKey('workout.id'), nullable=False)
    exercise_id = db.Column(db.Integer, db.ForeignKey('exercise.id'), nullable=True)
    custom_exercise_name = db.Column(db.String(100), nullable=True)
    sets = db.Column(db.Integer, nullable=False)
    reps = db.Column(db.Integer, nullable=False)
    weight = db.Column(db.Float, nullable=True)
    video_path = db.Column(db.String(256))
    ai_feedback = db.Column(db.Text)
    
    exercise = db.relationship('Exercise')

    def __repr__(self):
        name = self.exercise.exercise_name if self.exercise else self.custom_exercise_name
        return f'<WorkoutExercise {name} (Sets: {self.sets}, Reps: {self.reps}, Weight: {self.weight})>'

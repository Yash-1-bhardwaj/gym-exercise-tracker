from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed, FileRequired
from wtforms import StringField, PasswordField, BooleanField, SubmitField, SelectField, IntegerField, DateField, FloatField, RadioField
from wtforms.validators import DataRequired, Email, EqualTo, ValidationError, Optional
from app.models import User
from app import db
from datetime import date

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Sign In')

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    password_confirm = PasswordField(
        'Repeat Password', validators=[DataRequired(), EqualTo('password')]
    )
    submit = SubmitField('Register')

    def validate_username(self, username):
        user = db.session.scalar(db.select(User).where(User.username == username.data))
        if user is not None:
            raise ValidationError('Please use a different username.')

    def validate_email(self, email):
        user = db.session.scalar(db.select(User).where(User.email == email.data))
        if user is not None:
            raise ValidationError('Please use a different email address.')

class WorkoutForm(FlaskForm):
    workout_date = DateField('Date', default=date.today, validators=[DataRequired()])
    muscle_group = RadioField('Muscle Group', choices=[
        ('Chest', 'Chest'), ('Back', 'Back'), ('Biceps', 'Biceps'),
        ('Triceps', 'Triceps'), ('Shoulders', 'Shoulders'),
        ('Legs', 'Legs'), ('Core', 'Core')
    ], validators=[DataRequired()])
    submit = SubmitField('Start Workout')

class WorkoutExerciseForm(FlaskForm):
    exercise_id = SelectField('Exercise', coerce=int, validators=[Optional()])
    custom_exercise_name = StringField('Or Custom Exercise Name', validators=[Optional()])
    sets = IntegerField('Sets', validators=[DataRequired()])
    reps = IntegerField('Reps', validators=[DataRequired()])
    weight = FloatField('Weight (Optional)', validators=[Optional()])
    submit = SubmitField('Add Exercise')

    def validate(self, **kwargs):
        initial_validation = super(WorkoutExerciseForm, self).validate()
        if not initial_validation:
            return False
        
        if (not self.exercise_id.data or self.exercise_id.data == 0) and not self.custom_exercise_name.data:
            self.custom_exercise_name.errors.append('Must select an exercise or provide a custom name.')
            return False
            
        return True

class VideoUploadForm(FlaskForm):
    video = FileField('Workout Video', validators=[
        FileRequired(),
        FileAllowed(['mp4', 'mov', 'avi'], 'Video files only!')
    ])
    submit = SubmitField('Upload and Analyze')

class ProfileForm(FlaskForm):
    gender = SelectField('Gender', choices=[('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')], validators=[DataRequired()])
    age = IntegerField('Age', validators=[DataRequired()])
    weight = FloatField('Weight (kg)', validators=[DataRequired()])
    height = FloatField('Height (cm)', validators=[DataRequired()])
    submit = SubmitField('Complete Profile')

import os
from flask import Blueprint, render_template, jsonify, url_for, redirect, flash, request, current_app, send_from_directory
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app import db
from app.models import Workout, WorkoutExercise, Exercise
from app.forms import WorkoutForm, WorkoutExerciseForm, VideoUploadForm, ProfileForm
from app.ai import analyze_video
from datetime import datetime, timedelta

bp = Blueprint('main', __name__)

@bp.before_app_request
def check_profile_completion():
    if current_user.is_authenticated:
        if request.endpoint and request.endpoint not in ['static', 'auth.logout', 'main.complete_profile']:
            if current_user.height is None or current_user.weight is None:
                return redirect(url_for('main.complete_profile'))

@bp.route('/')
@bp.route('/index')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return render_template('landing.html', title='Welcome to GymTracker')

@bp.route('/dashboard')
@login_required
def dashboard():
    # Fetch recent workouts for the timeline
    recent_workouts = db.session.scalars(
        db.select(Workout)
        .where(Workout.user_id == current_user.id)
        .order_by(Workout.workout_date.desc())
        .limit(10)
    ).all()
    
    # Calculate Streak
    streak = 0
    all_dates = db.session.scalars(
        db.select(Workout.workout_date)
        .where(Workout.user_id == current_user.id)
        .order_by(Workout.workout_date.desc())
        .distinct()
    ).all()
    
    today = datetime.now().date()
    current_check_date = today
    
    if all_dates and all_dates[0] == today:
        streak = 1
        current_check_date = today - timedelta(days=1)
        for d in all_dates[1:]:
            if d == current_check_date:
                streak += 1
                current_check_date -= timedelta(days=1)
            else:
                break
    elif all_dates and all_dates[0] == today - timedelta(days=1):
        streak = 1
        current_check_date = today - timedelta(days=2)
        for d in all_dates[1:]:
            if d == current_check_date:
                streak += 1
                current_check_date -= timedelta(days=1)
            else:
                break
    
    # Total workouts count for badges
    total_workouts = db.session.scalar(
        db.select(db.func.count(Workout.id)).where(Workout.user_id == current_user.id)
    )
    
    return render_template('dashboard.html', title='Dashboard', recent_workouts=recent_workouts, streak=streak, total_workouts=total_workouts)

@bp.route('/api/calendar_events')
@login_required
def calendar_events():
    workouts = db.session.scalars(
        db.select(Workout).where(Workout.user_id == current_user.id)
    ).all()
    events = []
    for w in workouts:
        events.append({
            'title': w.muscle_group,
            'start': w.workout_date.isoformat(),
            'url': url_for('main.view_workout', id=w.id)
        })
    return jsonify(events)

@bp.route('/api/weekly_intensity')
@login_required
def weekly_intensity():
    today = datetime.now().date()
    start_date = today - timedelta(days=6)
    
    workouts = db.session.scalars(
        db.select(Workout).where(
            Workout.user_id == current_user.id,
            Workout.workout_date >= start_date,
            Workout.workout_date <= today
        ).order_by(Workout.workout_date)
    ).all()
    
    date_intensity = { (start_date + timedelta(days=i)).isoformat(): 0 for i in range(7) }
    
    for w in workouts:
        intensity = sum(ex.sets * ex.reps for ex in w.exercises)
        date_str = w.workout_date.isoformat()
        if date_str in date_intensity:
            date_intensity[date_str] += intensity
            
    return jsonify({
        'labels': list(date_intensity.keys()),
        'data': list(date_intensity.values())
    })

@bp.route('/log_workout', methods=['GET', 'POST'])
@login_required
def log_workout():
    form = WorkoutForm()
    if request.method == 'GET' and 'date' in request.args:
        try:
            form.workout_date.data = datetime.strptime(request.args.get('date'), '%Y-%m-%d').date()
        except ValueError:
            pass
            
    if form.validate_on_submit():
        workout = Workout(
            user_id=current_user.id,
            workout_date=form.workout_date.data,
            muscle_group=form.muscle_group.data
        )
        db.session.add(workout)
        db.session.commit()
        return redirect(url_for('main.view_workout', id=workout.id))
    return render_template('log_workout.html', title='Log Workout', form=form)

@bp.route('/workout/<int:id>', methods=['GET', 'POST'])
@login_required
def view_workout(id):
    workout = db.session.get(Workout, id)
    if not workout or workout.user_id != current_user.id:
        flash('Workout not found.')
        return redirect(url_for('main.dashboard'))
        
    form = WorkoutExerciseForm()
    exercises = db.session.scalars(
        db.select(Exercise).where(Exercise.muscle_group == workout.muscle_group)
    ).all()
    form.exercise_id.choices = [(0, '-- Select Default Exercise --')] + [(e.id, e.exercise_name) for e in exercises]
    
    if form.validate_on_submit():
        we = WorkoutExercise(
            workout_id=workout.id,
            sets=form.sets.data,
            reps=form.reps.data,
            weight=form.weight.data
        )
        if form.exercise_id.data and form.exercise_id.data != 0:
            we.exercise_id = form.exercise_id.data
        else:
            we.custom_exercise_name = form.custom_exercise_name.data
            
        db.session.add(we)
        db.session.commit()
        flash('Exercise added to workout!')
        return redirect(url_for('main.view_workout', id=workout.id))
        
    return render_template('log_workout_exercises.html', title='Workout Details', workout=workout, form=form)

@bp.route('/upload_video/<int:we_id>', methods=['GET', 'POST'])
@login_required
def upload_video(we_id):
    we = db.session.get(WorkoutExercise, we_id)
    if not we or we.workout.user_id != current_user.id:
        flash('Exercise not found.')
        return redirect(url_for('main.dashboard'))
        
    form = VideoUploadForm()
    if form.validate_on_submit():
        f = form.video.data
        original_filename = secure_filename(f.filename)
        filename = f"{current_user.id}_{we.id}_{int(datetime.now().timestamp())}_{original_filename}"
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        
        # 1. Save temporarily to EC2 so the AI can read it
        f.save(filepath)
        
        # 2. Run AI analysis on the local file
        exercise_name = we.exercise.exercise_name if we.exercise else we.custom_exercise_name
        feedback = analyze_video(filepath, exercise_name)
        we.ai_feedback = feedback
        
        # 3. Upload to S3!
        s3.upload_file(
            filepath,
            BUCKET_NAME,
            filename,
            ExtraArgs={
                "ContentType": f.content_type,
                "ContentDisposition": "inline"
            }
        )
        
        # 4. Save the S3 URL to your database (Make sure region matches your bucket!)
        s3_url = f"https://{BUCKET_NAME}.s3.ap-south-1.amazonaws.com/{filename}"
        we.video_path = s3_url
        
        # 5. Delete the temporary local file to keep EC2 clean
        if os.path.exists(filepath):
            os.remove(filepath)
            
        db.session.commit()
        flash('Video analyzed and safely stored in AWS S3!', 'success')
        return redirect(url_for('main.upload_video', we_id=we.id))
        
    return render_template('upload_video.html', title='Upload Video', we=we, form=form)

@bp.route('/uploads/<filename>')
@login_required
def uploaded_file(filename):
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], filename)

@bp.route('/complete_profile', methods=['GET', 'POST'])
@login_required
def complete_profile():
    form = ProfileForm()
    if form.validate_on_submit():
        current_user.gender = form.gender.data
        current_user.age = form.age.data
        current_user.weight = form.weight.data
        current_user.height = form.height.data
        db.session.commit()
        flash('Profile completed successfully!')
        return redirect(url_for('main.dashboard'))
    elif request.method == 'GET':
        form.gender.data = current_user.gender
        form.age.data = current_user.age
        form.weight.data = current_user.weight
        form.height.data = current_user.height
    return render_template('complete_profile.html', title='Complete Profile', form=form)

@bp.route('/profile')
@login_required
def profile():
    return render_template('profile.html', title='Profile')

@bp.route('/history')
@login_required
def history():
    workouts = db.session.scalars(
        db.select(Workout)
        .where(Workout.user_id == current_user.id)
        .order_by(Workout.workout_date.desc())
    ).all()
    
    # Group workouts by date for Section A (The Log)
    grouped_workouts = {}
    for w in workouts:
        date_str = w.workout_date.isoformat()
        if date_str not in grouped_workouts:
            grouped_workouts[date_str] = []
        grouped_workouts[date_str].append(w)
        
    return render_template('history.html', title='History', grouped_workouts=grouped_workouts)

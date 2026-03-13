from app import create_app, db
from app.models import Exercise

app = create_app()

default_exercises = [
    {'name': 'Bench Press', 'muscle': 'Chest'},
    {'name': 'Incline Dumbbell Press', 'muscle': 'Chest'},
    {'name': 'Pull-ups', 'muscle': 'Back'},
    {'name': 'Barbell Row', 'muscle': 'Back'},
    {'name': 'Barbell Curl', 'muscle': 'Biceps'},
    {'name': 'Hammer Curl', 'muscle': 'Biceps'},
    {'name': 'Triceps Pushdown', 'muscle': 'Triceps'},
    {'name': 'Overhead Triceps Extension', 'muscle': 'Triceps'},
    {'name': 'Overhead Press', 'muscle': 'Shoulders'},
    {'name': 'Lateral Raise', 'muscle': 'Shoulders'},
    {'name': 'Squat', 'muscle': 'Legs'},
    {'name': 'Leg Press', 'muscle': 'Legs'},
    {'name': 'Crunch', 'muscle': 'Core'},
    {'name': 'Plank', 'muscle': 'Core'}
]

def seed_database():
    with app.app_context():
        db.create_all()
        if not db.session.query(Exercise).first():
            for ex in default_exercises:
                exercise = Exercise(exercise_name=ex['name'], muscle_group=ex['muscle'])
                db.session.add(exercise)
            db.session.commit()
            print("Database seeded with default exercises.")
        else:
            print("Database already contains exercises. Skipping seed.")

if __name__ == '__main__':
    seed_database()

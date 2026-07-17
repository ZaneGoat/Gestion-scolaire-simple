from models import app, db, Class, Teacher, Subject, Student, Admin, Attendance, Grade
from datetime import datetime

def seed_data():
    with app.app_context():
        # Clean existing data
        db.drop_all()
        db.create_all()

        # Add Admins
        admin = Admin(username="admin", password="admin", role="admin")
        db.session.add(admin)

        # Add Teachers
        t1 = Teacher(full_name="Jean Dupont", email="jean@school.com", phone="0601020304", username="teacher1", password="password123", role="teacher")
        t2 = Teacher(full_name="Marie Curie", email="marie@school.com", phone="0605060708", username="teacher2", password="password123", role="teacher")
        db.session.add_all([t1, t2])
        db.session.commit()

        # Add Subjects
        s1 = Subject(name="Mathématiques", teacher_id=t1.id)
        s2 = Subject(name="Physique-Chimie", teacher_id=t2.id)
        db.session.add_all([s1, s2])
        db.session.commit()

        # Add Classes
        c1 = Class(name="1APIC", capacity=30, teacher_id=t1.id)
        c2 = Class(name="2APIC", capacity=25, teacher_id=t2.id)
        db.session.add_all([c1, c2])
        db.session.commit()

        # Add Students
        st1 = Student(student_number="S001", first_name="Ahmed", last_name="Alami", birth_date=datetime(2010, 5, 15), gender="Masculin", parent_phone="0611223344", address="Casablanca", class_id=c1.id)
        st2 = Student(student_number="S002", first_name="Fatima", last_name="Zahra", birth_date=datetime(2011, 8, 20), gender="Féminin", parent_phone="0655667788", address="Rabat", class_id=c1.id)
        db.session.add_all([st1, st2])
        db.session.commit()

        print("Données de test insérées avec succès !")
        print("Login Admin: admin / admin")
        print("Login Teacher: teacher1 / password123")

if __name__ == '__main__':
    seed_data()

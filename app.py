from flask import render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import app, db, Student, Teacher, Class, Subject, Admin, Attendance, Grade
from datetime import datetime
from sqlalchemy import func, case

# Flask-Login Setup
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    if user_id.startswith('admin:'):
        return Admin.query.get(int(user_id.split(':')[1]))
    elif user_id.startswith('teacher:'):
        return Teacher.query.get(int(user_id.split(':')[1]))
    return None

# --- Authentication Routes ---

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Check Admin
        user = Admin.query.filter_by(username=username).first()
        if user and user.password == password: # Note: Use hash in production
            login_user(user)
            return redirect(url_for('index'))
            
        # Check Teacher
        user = Teacher.query.filter_by(username=username).first()
        if user and user.password == password: # Note: Use hash in production
            login_user(user)
            return redirect(url_for('teacher_dashboard'))
            
        flash('Nom d\'utilisateur ou mot de passe incorrect.', 'danger')
        
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

# --- Admin Routes ---

@app.route('/')
@login_required
def index():
    if current_user.role != 'admin':
        return redirect(url_for('teacher_dashboard'))
        
    stats = {
        'total_students': Student.query.count(),
        'total_teachers': Teacher.query.count(),
        'total_classes': Class.query.count(),
        'total_subjects': Subject.query.count()
    }
    recent_students = Student.query.order_by(Student.created_at.desc()).limit(5).all()
    
    # Chart Data: Students per Class
    classes = Class.query.all()
    class_labels = [c.name for c in classes]
    students_per_class = [len(c.students) for c in classes]
    
    # Chart Data: Subjects per Teacher
    teachers = Teacher.query.all()
    teacher_labels = [t.full_name for t in teachers]
    subjects_per_teacher = [len(t.subjects) for t in teachers]
    
    return render_template('index.html', 
                           stats=stats, 
                           recent_students=recent_students,
                           class_labels=class_labels,
                           students_per_class=students_per_class,
                           teacher_labels=teacher_labels,
                           subjects_per_teacher=subjects_per_teacher)

@app.route('/students')
@login_required
def students():
    if current_user.role != 'admin':
        return redirect(url_for('teacher_dashboard'))
    search = request.args.get('search')
    if search:
        all_students = Student.query.filter(
            (Student.first_name.like(f'%{search}%')) | 
            (Student.last_name.like(f'%{search}%')) | 
            (Student.student_number.like(f'%{search}%'))
        ).all()
    else:
        all_students = Student.query.all()
    return render_template('students/list.html', students=all_students)

@app.route('/students/add', methods=['GET', 'POST'])
@login_required
def add_student():
    if current_user.role != 'admin': return redirect(url_for('teacher_dashboard'))
    classes = Class.query.all()
    if request.method == 'POST':
        # Auto-generate student number
        last_student = Student.query.order_by(Student.id.desc()).first()
        if last_student:
            last_id = int(last_student.student_number[1:])
            new_number = f"S{str(last_id + 1).zfill(3)}"
        else:
            new_number = "S001"
            
        new_student = Student(
            student_number=new_number,
            first_name=request.form['first_name'],
            last_name=request.form['last_name'],
            birth_date=datetime.strptime(request.form['birth_date'], '%Y-%m-%d'),
            gender=request.form['gender'],
            parent_phone=request.form['parent_phone'],
            address=request.form['address'],
            class_id=request.form['class_id']
        )
        db.session.add(new_student)
        db.session.commit()
        flash(f'Étudiant ajouté avec succès ! (N° {new_number})', 'success')
        return redirect(url_for('students'))
    return render_template('students/add.html', classes=classes)

@app.route('/students/view/<int:student_id>')
@login_required
def view_student(student_id):
    if current_user.role != 'admin': return redirect(url_for('teacher_dashboard'))
    student = Student.query.get_or_404(student_id)
    return render_template('students/view.html', student=student)

@app.route('/students/edit/<int:student_id>', methods=['GET', 'POST'])
@login_required
def edit_student(student_id):
    if current_user.role != 'admin': return redirect(url_for('teacher_dashboard'))
    student = Student.query.get_or_404(student_id)
    classes = Class.query.all()
    if request.method == 'POST':
        student.first_name = request.form['first_name']
        student.last_name = request.form['last_name']
        student.birth_date = datetime.strptime(request.form['birth_date'], '%Y-%m-%d')
        student.gender = request.form['gender']
        student.parent_phone = request.form['parent_phone']
        student.address = request.form['address']
        student.class_id = request.form['class_id']
        
        db.session.commit()
        flash(f'Informations de l\'étudiant {student.student_number} mises à jour !', 'success')
        return redirect(url_for('students'))
    return render_template('students/edit.html', student=student, classes=classes)

@app.route('/students/delete/<int:student_id>')
@login_required
def delete_student(student_id):
    if current_user.role != 'admin': return redirect(url_for('teacher_dashboard'))
    student = Student.query.get_or_404(student_id)
    
    # Delete related grades and attendance first to avoid FK constraints
    Attendance.query.filter_by(student_id=student.id).delete()
    Grade.query.filter_by(student_id=student.id).delete()
    
    db.session.delete(student)
    db.session.commit()
    flash('Étudiant supprimé avec succès !', 'success')
    return redirect(url_for('students'))

@app.route('/teachers')
@login_required
def teachers():
    if current_user.role != 'admin': return redirect(url_for('teacher_dashboard'))
    all_teachers = Teacher.query.all()
    return render_template('teachers/list.html', teachers=all_teachers)

@app.route('/teachers/add', methods=['GET', 'POST'])
@login_required
def add_teacher():
    if current_user.role != 'admin': return redirect(url_for('teacher_dashboard'))
    if request.method == 'POST':
        new_teacher = Teacher(
            full_name=request.form['full_name'],
            email=request.form['email'],
            phone=request.form['phone'],
            username=request.form['username'],
            password=request.form['password']
        )
        db.session.add(new_teacher)
        db.session.commit()
        flash('Enseignant ajouté avec succès !', 'success')
        return redirect(url_for('teachers'))
    return render_template('teachers/add.html')

@app.route('/teachers/edit/<int:teacher_id>', methods=['GET', 'POST'])
@login_required
def edit_teacher(teacher_id):
    if current_user.role != 'admin': return redirect(url_for('teacher_dashboard'))
    teacher = Teacher.query.get_or_404(teacher_id)
    if request.method == 'POST':
        teacher.full_name = request.form['full_name']
        teacher.email = request.form['email']
        teacher.phone = request.form['phone']
        teacher.username = request.form['username']
        if request.form['password']: # Ne change le mot de passe que s'il est rempli
            teacher.password = request.form['password']
            
        db.session.commit()
        flash(f'Informations de l\'enseignant {teacher.full_name} mises à jour !', 'success')
        return redirect(url_for('teachers'))
    return render_template('teachers/edit.html', teacher=teacher)

@app.route('/teachers/delete/<int:teacher_id>')
@login_required
def delete_teacher(teacher_id):
    if current_user.role != 'admin': return redirect(url_for('teacher_dashboard'))
    teacher = Teacher.query.get_or_404(teacher_id)
    
    # Check if teacher is main teacher of any class
    if teacher.main_classes:
        flash(f'Impossible de supprimer {teacher.full_name} car il est enseignant principal de classes.', 'danger')
        return redirect(url_for('teachers'))
        
    db.session.delete(teacher)
    db.session.commit()
    flash('Enseignant supprimé avec succès !', 'success')
    return redirect(url_for('teachers'))

@app.route('/classes')
@login_required
def classes():
    if current_user.role != 'admin': return redirect(url_for('teacher_dashboard'))
    all_classes = Class.query.all()
    return render_template('classes/list.html', classes=all_classes)

@app.route('/classes/add', methods=['GET', 'POST'])
@login_required
def add_class():
    if current_user.role != 'admin': return redirect(url_for('teacher_dashboard'))
    teachers = Teacher.query.all()
    all_subjects = Subject.query.all()
    if request.method == 'POST':
        new_class = Class(
            name=request.form['name'],
            capacity=request.form['capacity'],
            teacher_id=request.form['teacher_id']
        )
        subject_ids = request.form.getlist('subjects')
        for sid in subject_ids:
            sub = Subject.query.get(int(sid))
            if sub:
                new_class.subjects.append(sub)
                
        db.session.add(new_class)
        db.session.commit()
        flash('Classe créée avec succès !', 'success')
        return redirect(url_for('classes'))
    return render_template('classes/add.html', teachers=teachers, all_subjects=all_subjects)

@app.route('/classes/edit/<int:class_id>', methods=['GET', 'POST'])
@login_required
def edit_class(class_id):
    if current_user.role != 'admin': return redirect(url_for('teacher_dashboard'))
    target_class = Class.query.get_or_404(class_id)
    teachers = Teacher.query.all()
    all_subjects = Subject.query.all()
    if request.method == 'POST':
        target_class.name = request.form['name']
        target_class.capacity = request.form['capacity']
        target_class.teacher_id = request.form['teacher_id']
        
        target_class.subjects = []
        subject_ids = request.form.getlist('subjects')
        for sid in subject_ids:
            sub = Subject.query.get(int(sid))
            if sub:
                target_class.subjects.append(sub)
        
        db.session.commit()
        flash(f'Classe {target_class.name} mise à jour !', 'success')
        return redirect(url_for('classes'))
    return render_template('classes/edit.html', target_class=target_class, teachers=teachers, all_subjects=all_subjects)

@app.route('/classes/delete/<int:class_id>')
@login_required
def delete_class(class_id):
    if current_user.role != 'admin': return redirect(url_for('teacher_dashboard'))
    target_class = Class.query.get_or_404(class_id)
    
    # Check if there are students in this class
    if target_class.students:
        flash(f'Impossible de supprimer la classe {target_class.name} car elle contient des étudiants.', 'danger')
        return redirect(url_for('classes'))
        
    db.session.delete(target_class)
    db.session.commit()
    flash('Classe supprimée avec succès !', 'success')
    return redirect(url_for('classes'))

@app.route('/subjects')
@login_required
def subjects():
    if current_user.role != 'admin': return redirect(url_for('teacher_dashboard'))
    all_subjects = Subject.query.all()
    return render_template('subjects/list.html', subjects=all_subjects)

@app.route('/subjects/add', methods=['GET', 'POST'])
@login_required
def add_subject():
    if current_user.role != 'admin': return redirect(url_for('teacher_dashboard'))
    teachers = Teacher.query.all()
    if request.method == 'POST':
        new_subject = Subject(
            name=request.form['name'],
            teacher_id=request.form['teacher_id']
        )
        db.session.add(new_subject)
        db.session.commit()
        flash('Matière ajoutée avec succès !', 'success')
        return redirect(url_for('subjects'))
    return render_template('subjects/add.html', teachers=teachers)

@app.route('/subjects/edit/<int:subject_id>', methods=['GET', 'POST'])
@login_required
def edit_subject(subject_id):
    if current_user.role != 'admin': return redirect(url_for('teacher_dashboard'))
    subject = Subject.query.get_or_404(subject_id)
    teachers = Teacher.query.all()
    if request.method == 'POST':
        subject.name = request.form['name']
        subject.teacher_id = request.form['teacher_id']
        
        db.session.commit()
        flash(f'Matière {subject.name} mise à jour !', 'success')
        return redirect(url_for('subjects'))
    return render_template('subjects/edit.html', subject=subject, teachers=teachers)

@app.route('/subjects/delete/<int:subject_id>')
@login_required
def delete_subject(subject_id):
    if current_user.role != 'admin': return redirect(url_for('teacher_dashboard'))
    subject = Subject.query.get_or_404(subject_id)
    
    # Check if there are grades associated with this subject
    if Grade.query.filter_by(subject_id=subject.id).first():
        flash(f'Impossible de supprimer la matière {subject.name} car elle contient des notes enregistrées.', 'danger')
        return redirect(url_for('subjects'))
        
    db.session.delete(subject)
    db.session.commit()
    flash('Matière supprimée avec succès !', 'success')
    return redirect(url_for('subjects'))

@app.route('/admin/grades', methods=['GET'])
@login_required
def admin_grades():
    if current_user.role != 'admin': return redirect(url_for('teacher_dashboard'))
    
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    
    query = Student.query.join(Grade).distinct()
    
    if search:
        query = query.filter(Student.first_name.ilike(f'%{search}%') | Student.last_name.ilike(f'%{search}%') | Student.student_number.ilike(f'%{search}%'))
        
    pagination = query.order_by(Student.last_name).paginate(page=page, per_page=15, error_out=False)
    students = pagination.items
    
    # Pre-fetch grades for these students
    student_ids = [s.id for s in students]
    grades = Grade.query.filter(Grade.student_id.in_(student_ids)).all()
    
    grades_by_student = {}
    for grade in grades:
        if grade.student_id not in grades_by_student:
            grades_by_student[grade.student_id] = []
        grades_by_student[grade.student_id].append(grade)
    
    return render_template('admin/grades_overview.html', 
                           pagination=pagination, 
                           students=students, 
                           grades_by_student=grades_by_student,
                           search=search)

@app.route('/admin/attendances')
@login_required
def admin_attendances():
    if current_user.role != 'admin': return redirect(url_for('teacher_dashboard'))
    
    class_id = request.args.get('class_id', type=int)
    
    # Base query for grouping
    query = db.session.query(
        Student,
        func.count(case((Attendance.status == 'Absent', 1))).label('absences'),
        func.count(case((Attendance.status == 'En retard', 1))).label('retards')
    ).join(Attendance, Student.id == Attendance.student_id)

    if class_id:
        query = query.filter(Student.class_id == class_id)
        
    student_summaries = query.group_by(Student.id).all()
    classes = Class.query.all()
    return render_template('admin/attendances.html', student_summaries=student_summaries, classes=classes)

@app.route('/teacher/attendances')
@login_required
def teacher_attendances_list():
    if current_user.role not in ['teacher', 'admin']: return redirect(url_for('index'))
    
    class_id = request.args.get('class_id', type=int)
    
    # Teachers see summaries of students based on their records
    query = db.session.query(
        Student,
        func.count(case((Attendance.status == 'Absent', 1))).label('absences'),
        func.count(case((Attendance.status == 'En retard', 1))).label('retards')
    ).join(Attendance, Student.id == Attendance.student_id).filter(Attendance.teacher_id == current_user.id)

    if class_id:
        query = query.filter(Student.class_id == class_id)
        
    student_summaries = query.group_by(Student.id).all()
    classes = Class.query.all() if current_user.role == 'admin' else Class.query.filter((Class.teacher_id == current_user.id) | (Class.subjects.any(Subject.teacher_id == current_user.id))).all()
    return render_template('teacher/attendances_list.html', student_summaries=student_summaries, classes=classes)

@app.route('/attendance/student/<int:student_id>')
@login_required
def student_attendance_details(student_id):
    student = Student.query.get_or_404(student_id)
    
    if current_user.role == 'teacher':
        # Check if student is in a class managed by this teacher or teacher recorded anything
        is_managed = Class.query.filter_by(id=student.class_id, teacher_id=current_user.id).first()
        if not is_managed:
            any_rec = Attendance.query.filter_by(student_id=student_id, teacher_id=current_user.id).first()
            if not any_rec:
                flash('Accès non autorisé.', 'danger')
                return redirect(url_for('teacher_dashboard'))

    attendances = Attendance.query.filter_by(student_id=student_id).order_by(Attendance.date.desc()).all()
    return render_template('attendance_details.html', student=student, attendances=attendances)

@app.route('/attendance/edit/<int:attendance_id>', methods=['GET', 'POST'])
@login_required
def edit_attendance(attendance_id):
    attendance = Attendance.query.get_or_404(attendance_id)
    
    # Permission check: Admin or the Teacher who recorded it
    if current_user.role == 'teacher' and attendance.teacher_id != current_user.id:
        flash('Accès non autorisé.', 'danger')
        return redirect(url_for('teacher_dashboard'))
        
    if request.method == 'POST':
        attendance.status = request.form.get('status')
        db.session.commit()
        flash('Présence mise à jour !', 'success')
        if current_user.role == 'admin':
            return redirect(url_for('admin_attendances'))
        return redirect(url_for('teacher_attendances_list'))
        
    return render_template('attendance_edit.html', attendance=attendance)

@app.route('/attendance/delete/<int:attendance_id>')
@login_required
def delete_attendance(attendance_id):
    attendance = Attendance.query.get_or_404(attendance_id)
    if current_user.role == 'teacher' and attendance.teacher_id != current_user.id:
        flash('Accès non autorisé.', 'danger')
        return redirect(url_for('teacher_dashboard'))
        
    db.session.delete(attendance)
    db.session.commit()
    flash('Enregistrement supprimé.', 'success')
    if current_user.role == 'admin':
        return redirect(url_for('admin_attendances'))
    return redirect(url_for('teacher_attendances_list'))

# --- Teacher Portal Routes ---

@app.route('/teacher/dashboard')
@login_required
def teacher_dashboard():
    if current_user.role not in ['teacher', 'admin']:
        return redirect(url_for('index'))
    
    # Classes where the teacher is either main teacher or teaches a subject
    assigned_classes = set([s.current_class for s in Student.query.join(Class).all() if current_user in [sub.assigned_teacher for sub in s.current_class.main_teacher.subjects]]) if current_user.role == 'teacher' else []
    # Correction: simpler logic
    classes = Class.query.all() if current_user.role == 'admin' else Class.query.filter((Class.teacher_id == current_user.id) | (Class.subjects.any(Subject.teacher_id == current_user.id))).all()
    subjects = Subject.query.all() if current_user.role == 'admin' else Subject.query.filter_by(teacher_id=current_user.id).all()
    
    total_students = sum([len(c.students) for c in classes])
    
    return render_template('teacher/dashboard.html', classes=classes, subjects=subjects, total_students=total_students)

@app.route('/teacher/attendance', methods=['GET', 'POST'])
@login_required
def manage_attendance():
    if current_user.role not in ['teacher', 'admin']: return redirect(url_for('index'))
    classes = Class.query.all() if current_user.role == 'admin' else Class.query.filter((Class.teacher_id == current_user.id) | (Class.subjects.any(Subject.teacher_id == current_user.id))).all()
    
    class_id = request.args.get('class_id', type=int)
    date_str = request.args.get('date', datetime.utcnow().strftime('%Y-%m-%d'))
    selected_class = Class.query.get(class_id) if class_id else None
    
    if request.method == 'POST':
        class_id = request.form.get('class_id')
        date = datetime.strptime(request.form.get('date'), '%Y-%m-%d').date()
        
        # Clear existing attendance for this class/date
        Attendance.query.filter_by(class_id=class_id, date=date).delete()
        
        for key, value in request.form.items():
            if key.startswith('status_'):
                student_id = key.split('_')[1]
                attendance = Attendance(
                    student_id=student_id,
                    class_id=class_id,
                    teacher_id=Class.query.get(class_id).teacher_id if current_user.role == 'admin' else current_user.id,
                    date=date,
                    status=value
                )
                db.session.add(attendance)
        
        db.session.commit()
        flash('Présences enregistrées avec succès !', 'success')
        return redirect(url_for('manage_attendance', class_id=class_id, date=date_str))
        
    return render_template('teacher/attendance.html', classes=classes, selected_class=selected_class, date=date_str)

@app.route('/teacher/grades', methods=['GET', 'POST'])
@login_required
def manage_grades():
    if current_user.role not in ['teacher', 'admin']: return redirect(url_for('index'))
    classes = Class.query.all() if current_user.role == 'admin' else Class.query.filter((Class.teacher_id == current_user.id) | (Class.subjects.any(Subject.teacher_id == current_user.id))).all()
    subjects = Subject.query.all() if current_user.role == 'admin' else Subject.query.filter_by(teacher_id=current_user.id).all()
    
    class_id = request.args.get('class_id', type=int)
    subject_id = request.args.get('subject_id', type=int)
    exam_name = request.args.get('exam_name', 'Contrôle 1')
    
    selected_class = Class.query.get(class_id) if class_id else None
    selected_subject = Subject.query.get(subject_id) if subject_id else None
    
    if request.method == 'POST':
        class_id = request.form.get('class_id')
        subject_id = request.form.get('subject_id')
        exam_name = request.form.get('exam_name')
        
        for key, value in request.form.items():
            if key.startswith('grade_'):
                student_id = key.split('_')[1]
                if value: # Only save if a value is entered
                    # Check if grade exists
                    grade = Grade.query.filter_by(student_id=student_id, subject_id=subject_id, exam_name=exam_name).first()
                    if grade:
                        grade.value = float(value)
                    else:
                        grade = Grade(
                            student_id=student_id,
                            subject_id=subject_id,
                            exam_name=exam_name,
                            value=float(value)
                        )
                        db.session.add(grade)
        
        db.session.commit()
        flash('Notes enregistrées avec succès !', 'success')
        return redirect(url_for('manage_grades', class_id=class_id, subject_id=subject_id, exam_name=exam_name))

    return render_template('teacher/grades.html', classes=classes, subjects=subjects, selected_class=selected_class, selected_subject=selected_subject, exam_name=exam_name)

@app.route('/teacher/report/student/<int:student_id>')
@login_required
def student_report(student_id):
    student = Student.query.get_or_404(student_id)
    if current_user.role == 'teacher' and student.current_class.teacher_id != current_user.id:
        flash('Accès non autorisé.', 'danger')
        return redirect(url_for('teacher_dashboard'))
    
    # Calculate attendance rate
    total_days = Attendance.query.filter_by(student_id=student_id).count()
    present_days = Attendance.query.filter_by(student_id=student_id, status='Présent').count()
    attendance_rate = (present_days / total_days * 100) if total_days > 0 else 0
    
    # Get grades by subject
    subjects = Subject.query.all()
    grades_by_subject = {}
    total_avg_sum = 0
    subject_count = 0
    for sub in subjects:
        grades = Grade.query.filter_by(student_id=student_id, subject_id=sub.id).all()
        if grades:
            avg = sum([g.value for g in grades]) / len(grades)
            grades_by_subject[sub.name] = {'grades': grades, 'average': round(avg, 2)}
            total_avg_sum += avg
            subject_count += 1
            
    note_generale = round(total_avg_sum / subject_count, 2) if subject_count > 0 else 0

    return render_template('teacher/student_report.html', student=student, attendance_rate=round(attendance_rate, 2), grades_by_subject=grades_by_subject, note_generale=note_generale)

@app.route('/teacher/report/class/<int:class_id>')
@login_required
def class_report(class_id):
    target_class = Class.query.get_or_404(class_id)
    if current_user.role == 'teacher' and target_class.teacher_id != current_user.id:
        flash('Accès non autorisé.', 'danger')
        return redirect(url_for('teacher_dashboard'))
        
    student_stats = []
    for student in target_class.students:
        # Attendance
        total_days = Attendance.query.filter_by(student_id=student.id).count()
        present_days = Attendance.query.filter_by(student_id=student.id, status='Présent').count()
        att_rate = (present_days / total_days * 100) if total_days > 0 else 0
        
        # Grade Average
        grades = Grade.query.filter_by(student_id=student.id).all()
        avg_grade = (sum([g.value for g in grades]) / len(grades)) if grades else 0
        
        student_stats.append({
            'name': f"{student.first_name} {student.last_name}",
            'attendance_rate': round(att_rate, 2),
            'average_grade': round(avg_grade, 2)
        })

    return render_template('teacher/class_report.html', target_class=target_class, student_stats=student_stats)

if __name__ == '__main__':
    app.run(debug=True)

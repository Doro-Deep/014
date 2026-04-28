from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, User, Student, Teacher, Major, Class, Course, CourseOffering, Enrollment
from werkzeug.security import generate_password_hash
from sqlalchemy.exc import IntegrityError

admin = Blueprint('admin', __name__)

@admin.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'admin':
        flash('您没有权限访问此页面', 'danger')
        return redirect(url_for('main.index'))
    
    total_students = Student.query.count()
    total_teachers = Teacher.query.count()
    total_courses = Course.query.count()
    total_majors = Major.query.count()
    total_classes = Class.query.count()
    total_offerings = CourseOffering.query.count()
    
    recent_enrollments = Enrollment.query.order_by(
        Enrollment.enrollment_time.desc()
    ).limit(10).all()
    
    enrollment_list = []
    for enrollment in recent_enrollments:
        student = enrollment.student
        user = student.user
        offering = enrollment.offering
        course = offering.course
        
        enrollment_list.append({
            'student_name': user.name,
            'student_id': student.student_id,
            'course_name': course.course_name,
            'status': enrollment.status,
            'enrollment_time': enrollment.enrollment_time
        })
    
    return render_template('admin/dashboard.html',
                           total_students=total_students,
                           total_teachers=total_teachers,
                           total_courses=total_courses,
                           total_majors=total_majors,
                           total_classes=total_classes,
                           total_offerings=total_offerings,
                           recent_enrollments=enrollment_list)

@admin.route('/majors')
@login_required
def majors():
    if current_user.role != 'admin':
        flash('您没有权限访问此页面', 'danger')
        return redirect(url_for('main.index'))
    
    all_majors = Major.query.all()
    
    major_list = []
    for major in all_majors:
        class_count = len(major.classes)
        major_list.append({
            'id': major.id,
            'major_code': major.major_code,
            'major_name': major.major_name,
            'description': major.description,
            'class_count': class_count
        })
    
    return render_template('admin/majors.html', majors=major_list)

@admin.route('/major/add', methods=['GET', 'POST'])
@login_required
def add_major():
    if current_user.role != 'admin':
        flash('您没有权限访问此页面', 'danger')
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        major_code = request.form.get('major_code')
        major_name = request.form.get('major_name')
        description = request.form.get('description')
        
        if not major_code or not major_name:
            flash('请填写必填项', 'danger')
        else:
            try:
                new_major = Major(
                    major_code=major_code,
                    major_name=major_name,
                    description=description
                )
                
                db.session.add(new_major)
                db.session.commit()
                
                flash(f'成功添加专业：{major_name}', 'success')
                return redirect(url_for('admin.majors'))
            except IntegrityError:
                db.session.rollback()
                flash('专业代码已存在', 'danger')
    
    return render_template('admin/add_major.html')

@admin.route('/major/edit/<int:major_id>', methods=['GET', 'POST'])
@login_required
def edit_major(major_id):
    if current_user.role != 'admin':
        flash('您没有权限访问此页面', 'danger')
        return redirect(url_for('main.index'))
    
    major = Major.query.get_or_404(major_id)
    
    if request.method == 'POST':
        major_code = request.form.get('major_code')
        major_name = request.form.get('major_name')
        description = request.form.get('description')
        
        if major_code:
            major.major_code = major_code
        if major_name:
            major.major_name = major_name
        if description:
            major.description = description
        
        db.session.commit()
        flash('专业信息更新成功', 'success')
        return redirect(url_for('admin.majors'))
    
    return render_template('admin/edit_major.html', major=major)

@admin.route('/major/delete/<int:major_id>', methods=['POST'])
@login_required
def delete_major(major_id):
    if current_user.role != 'admin':
        flash('您没有权限执行此操作', 'danger')
        return redirect(url_for('main.index'))
    
    major = Major.query.get_or_404(major_id)
    
    if major.classes:
        flash('该专业下还有班级，无法删除', 'danger')
        return redirect(url_for('admin.majors'))
    
    major_name = major.major_name
    
    db.session.delete(major)
    db.session.commit()
    
    flash(f'成功删除专业：{major_name}', 'success')
    return redirect(url_for('admin.majors'))

@admin.route('/classes')
@login_required
def classes():
    if current_user.role != 'admin':
        flash('您没有权限访问此页面', 'danger')
        return redirect(url_for('main.index'))
    
    all_classes = Class.query.all()
    
    class_list = []
    for cls in all_classes:
        student_count = len(cls.students)
        class_list.append({
            'id': cls.id,
            'class_code': cls.class_code,
            'class_name': cls.class_name,
            'major_name': cls.major.major_name,
            'grade': cls.grade,
            'student_count': student_count
        })
    
    return render_template('admin/classes.html', classes=class_list)

@admin.route('/class/add', methods=['GET', 'POST'])
@login_required
def add_class():
    if current_user.role != 'admin':
        flash('您没有权限访问此页面', 'danger')
        return redirect(url_for('main.index'))
    
    all_majors = Major.query.all()
    
    if request.method == 'POST':
        class_code = request.form.get('class_code')
        class_name = request.form.get('class_name')
        major_id = request.form.get('major_id')
        grade = request.form.get('grade')
        
        if not class_code or not class_name or not major_id or not grade:
            flash('请填写必填项', 'danger')
        else:
            try:
                new_class = Class(
                    class_code=class_code,
                    class_name=class_name,
                    major_id=int(major_id),
                    grade=int(grade)
                )
                
                db.session.add(new_class)
                db.session.commit()
                
                flash(f'成功添加班级：{class_name}', 'success')
                return redirect(url_for('admin.classes'))
            except IntegrityError:
                db.session.rollback()
                flash('班级代码已存在', 'danger')
    
    return render_template('admin/add_class.html', majors=all_majors)

@admin.route('/class/edit/<int:class_id>', methods=['GET', 'POST'])
@login_required
def edit_class(class_id):
    if current_user.role != 'admin':
        flash('您没有权限访问此页面', 'danger')
        return redirect(url_for('main.index'))
    
    cls = Class.query.get_or_404(class_id)
    all_majors = Major.query.all()
    
    if request.method == 'POST':
        class_code = request.form.get('class_code')
        class_name = request.form.get('class_name')
        major_id = request.form.get('major_id')
        grade = request.form.get('grade')
        
        if class_code:
            cls.class_code = class_code
        if class_name:
            cls.class_name = class_name
        if major_id:
            cls.major_id = int(major_id)
        if grade:
            cls.grade = int(grade)
        
        db.session.commit()
        flash('班级信息更新成功', 'success')
        return redirect(url_for('admin.classes'))
    
    return render_template('admin/edit_class.html', cls=cls, majors=all_majors)

@admin.route('/class/delete/<int:class_id>', methods=['POST'])
@login_required
def delete_class(class_id):
    if current_user.role != 'admin':
        flash('您没有权限执行此操作', 'danger')
        return redirect(url_for('main.index'))
    
    cls = Class.query.get_or_404(class_id)
    
    if cls.students:
        flash('该班级下还有学生，无法删除', 'danger')
        return redirect(url_for('admin.classes'))
    
    class_name = cls.class_name
    
    db.session.delete(cls)
    db.session.commit()
    
    flash(f'成功删除班级：{class_name}', 'success')
    return redirect(url_for('admin.classes'))

@admin.route('/courses')
@login_required
def courses():
    if current_user.role != 'admin':
        flash('您没有权限访问此页面', 'danger')
        return redirect(url_for('main.index'))
    
    all_courses = Course.query.all()
    
    course_list = []
    for course in all_courses:
        offering_count = len(course.course_offerings)
        course_list.append({
            'id': course.id,
            'course_code': course.course_code,
            'course_name': course.course_name,
            'credits': course.credits,
            'hours': course.hours,
            'description': course.description,
            'offering_count': offering_count
        })
    
    return render_template('admin/courses.html', courses=course_list)

@admin.route('/course/add', methods=['GET', 'POST'])
@login_required
def add_course():
    if current_user.role != 'admin':
        flash('您没有权限访问此页面', 'danger')
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        course_code = request.form.get('course_code')
        course_name = request.form.get('course_name')
        credits = request.form.get('credits')
        hours = request.form.get('hours')
        description = request.form.get('description')
        
        if not course_code or not course_name or not credits or not hours:
            flash('请填写必填项', 'danger')
        else:
            try:
                new_course = Course(
                    course_code=course_code,
                    course_name=course_name,
                    credits=float(credits),
                    hours=int(hours),
                    description=description
                )
                
                db.session.add(new_course)
                db.session.commit()
                
                flash(f'成功添加课程：{course_name}', 'success')
                return redirect(url_for('admin.courses'))
            except IntegrityError:
                db.session.rollback()
                flash('课程代码已存在', 'danger')
    
    return render_template('admin/add_course.html')

@admin.route('/course/edit/<int:course_id>', methods=['GET', 'POST'])
@login_required
def edit_course(course_id):
    if current_user.role != 'admin':
        flash('您没有权限访问此页面', 'danger')
        return redirect(url_for('main.index'))
    
    course = Course.query.get_or_404(course_id)
    
    if request.method == 'POST':
        course_code = request.form.get('course_code')
        course_name = request.form.get('course_name')
        credits = request.form.get('credits')
        hours = request.form.get('hours')
        description = request.form.get('description')
        
        if course_code:
            course.course_code = course_code
        if course_name:
            course.course_name = course_name
        if credits:
            course.credits = float(credits)
        if hours:
            course.hours = int(hours)
        if description:
            course.description = description
        
        db.session.commit()
        flash('课程信息更新成功', 'success')
        return redirect(url_for('admin.courses'))
    
    return render_template('admin/edit_course.html', course=course)

@admin.route('/course/delete/<int:course_id>', methods=['POST'])
@login_required
def delete_course(course_id):
    if current_user.role != 'admin':
        flash('您没有权限执行此操作', 'danger')
        return redirect(url_for('main.index'))
    
    course = Course.query.get_or_404(course_id)
    
    if course.course_offerings:
        flash('该课程下还有开课记录，无法删除', 'danger')
        return redirect(url_for('admin.courses'))
    
    course_name = course.course_name
    
    db.session.delete(course)
    db.session.commit()
    
    flash(f'成功删除课程：{course_name}', 'success')
    return redirect(url_for('admin.courses'))

@admin.route('/students')
@login_required
def students():
    if current_user.role != 'admin':
        flash('您没有权限访问此页面', 'danger')
        return redirect(url_for('main.index'))
    
    all_students = Student.query.all()
    
    student_list = []
    for student in all_students:
        user = student.user
        class_info = student.class_info
        
        student_list.append({
            'id': student.id,
            'user_id': user.id,
            'student_id': student.student_id,
            'name': user.name,
            'username': user.username,
            'class_name': class_info.class_name,
            'gender': student.gender,
            'phone': student.phone,
            'email': student.email
        })
    
    return render_template('admin/students.html', students=student_list)

@admin.route('/student/add', methods=['GET', 'POST'])
@login_required
def add_student():
    if current_user.role != 'admin':
        flash('您没有权限访问此页面', 'danger')
        return redirect(url_for('main.index'))
    
    all_classes = Class.query.all()
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        name = request.form.get('name')
        student_id = request.form.get('student_id')
        class_id = request.form.get('class_id')
        gender = request.form.get('gender')
        phone = request.form.get('phone')
        email = request.form.get('email')
        
        if not username or not password or not name or not student_id or not class_id or not gender:
            flash('请填写必填项', 'danger')
        else:
            try:
                new_user = User(
                    username=username,
                    role='student',
                    name=name
                )
                new_user.set_password(password)
                
                db.session.add(new_user)
                db.session.flush()
                
                new_student = Student(
                    user_id=new_user.id,
                    student_id=student_id,
                    class_id=int(class_id),
                    gender=gender,
                    phone=phone,
                    email=email
                )
                
                db.session.add(new_student)
                db.session.commit()
                
                flash(f'成功添加学生：{name}', 'success')
                return redirect(url_for('admin.students'))
            except IntegrityError:
                db.session.rollback()
                flash('用户名或学号已存在', 'danger')
    
    return render_template('admin/add_student.html', classes=all_classes)

@admin.route('/teachers')
@login_required
def teachers():
    if current_user.role != 'admin':
        flash('您没有权限访问此页面', 'danger')
        return redirect(url_for('main.index'))
    
    all_teachers = Teacher.query.all()
    
    teacher_list = []
    for teacher in all_teachers:
        user = teacher.user
        
        teacher_list.append({
            'id': teacher.id,
            'user_id': user.id,
            'teacher_id': teacher.teacher_id,
            'name': user.name,
            'username': user.username,
            'title': teacher.title,
            'department': teacher.department,
            'gender': teacher.gender,
            'phone': teacher.phone,
            'email': teacher.email
        })
    
    return render_template('admin/teachers.html', teachers=teacher_list)

@admin.route('/teacher/add', methods=['GET', 'POST'])
@login_required
def add_teacher():
    if current_user.role != 'admin':
        flash('您没有权限访问此页面', 'danger')
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        name = request.form.get('name')
        teacher_id = request.form.get('teacher_id')
        title = request.form.get('title')
        department = request.form.get('department')
        gender = request.form.get('gender')
        phone = request.form.get('phone')
        email = request.form.get('email')
        
        if not username or not password or not name or not teacher_id or not title or not department or not gender:
            flash('请填写必填项', 'danger')
        else:
            try:
                new_user = User(
                    username=username,
                    role='teacher',
                    name=name
                )
                new_user.set_password(password)
                
                db.session.add(new_user)
                db.session.flush()
                
                new_teacher = Teacher(
                    user_id=new_user.id,
                    teacher_id=teacher_id,
                    title=title,
                    department=department,
                    gender=gender,
                    phone=phone,
                    email=email
                )
                
                db.session.add(new_teacher)
                db.session.commit()
                
                flash(f'成功添加教师：{name}', 'success')
                return redirect(url_for('admin.teachers'))
            except IntegrityError:
                db.session.rollback()
                flash('用户名或工号已存在', 'danger')
    
    return render_template('admin/add_teacher.html')

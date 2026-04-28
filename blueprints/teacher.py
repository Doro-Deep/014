from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, Teacher, CourseOffering, Course, Enrollment, Student, User
from sqlalchemy import and_

teacher = Blueprint('teacher', __name__)

@teacher.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'teacher':
        flash('您没有权限访问此页面', 'danger')
        return redirect(url_for('main.index'))
    
    teacher_info = Teacher.query.filter_by(user_id=current_user.id).first()
    
    if not teacher_info:
        flash('教师信息不存在', 'danger')
        return redirect(url_for('main.index'))
    
    offerings = CourseOffering.query.filter_by(teacher_id=teacher_info.id).all()
    
    course_list = []
    total_students = 0
    
    for offering in offerings:
        course = offering.course
        
        course_list.append({
            'offering_id': offering.id,
            'course_code': course.course_code,
            'course_name': course.course_name,
            'credits': course.credits,
            'hours': course.hours,
            'semester': offering.semester,
            'classroom': offering.classroom,
            'time_slot': offering.time_slot,
            'max_students': offering.max_students,
            'current_students': offering.current_students
        })
        total_students += offering.current_students
    
    return render_template('teacher/dashboard.html',
                           teacher_info=teacher_info,
                           courses=course_list,
                           total_students=total_students)

@teacher.route('/courses')
@login_required
def courses():
    if current_user.role != 'teacher':
        flash('您没有权限访问此页面', 'danger')
        return redirect(url_for('main.index'))
    
    teacher_info = Teacher.query.filter_by(user_id=current_user.id).first()
    
    semester = request.args.get('semester', '2024-2025-1')
    
    offerings = CourseOffering.query.filter_by(
        teacher_id=teacher_info.id,
        semester=semester
    ).all()
    
    course_list = []
    for offering in offerings:
        course = offering.course
        
        course_list.append({
            'offering_id': offering.id,
            'course_code': course.course_code,
            'course_name': course.course_name,
            'credits': course.credits,
            'hours': course.hours,
            'semester': offering.semester,
            'classroom': offering.classroom,
            'time_slot': offering.time_slot,
            'max_students': offering.max_students,
            'current_students': offering.current_students
        })
    
    return render_template('teacher/courses.html',
                           courses=course_list,
                           current_semester=semester)

@teacher.route('/course/<int:offering_id>/students')
@login_required
def course_students(offering_id):
    if current_user.role != 'teacher':
        flash('您没有权限访问此页面', 'danger')
        return redirect(url_for('main.index'))
    
    teacher_info = Teacher.query.filter_by(user_id=current_user.id).first()
    offering = CourseOffering.query.get_or_404(offering_id)
    
    if offering.teacher_id != teacher_info.id:
        flash('您没有权限查看此课程的学生信息', 'danger')
        return redirect(url_for('teacher.courses'))
    
    course = offering.course
    
    active_enrollments = Enrollment.query.filter_by(
        offering_id=offering_id, 
        status='active'
    ).all()
    
    student_list = []
    for enrollment in active_enrollments:
        student = enrollment.student
        user = student.user
        class_info = student.class_info
        
        student_list.append({
            'student_id': student.student_id,
            'name': user.name,
            'gender': student.gender,
            'class_name': class_info.class_name,
            'phone': student.phone,
            'email': student.email,
            'enrollment_time': enrollment.enrollment_time
        })
    
    return render_template('teacher/course_students.html',
                           course=course,
                           offering=offering,
                           students=student_list)

@teacher.route('/add_course', methods=['GET', 'POST'])
@login_required
def add_course():
    if current_user.role != 'teacher':
        flash('您没有权限访问此页面', 'danger')
        return redirect(url_for('main.index'))
    
    teacher_info = Teacher.query.filter_by(user_id=current_user.id).first()
    
    all_courses = Course.query.all()
    
    if request.method == 'POST':
        course_id = request.form.get('course_id')
        semester = request.form.get('semester')
        max_students = request.form.get('max_students', 50)
        classroom = request.form.get('classroom')
        time_slot = request.form.get('time_slot')
        
        if not course_id or not semester:
            flash('请填写必填项', 'danger')
        else:
            try:
                max_students_int = int(max_students)
                if max_students_int < 1:
                    flash('最大选课人数必须大于0', 'danger')
                else:
                    course = Course.query.get(course_id)
                    if not course:
                        flash('课程不存在', 'danger')
                    else:
                        existing = CourseOffering.query.filter_by(
                            course_id=course_id,
                            teacher_id=teacher_info.id,
                            semester=semester
                        ).first()
                        
                        if existing:
                            flash('您在该学期已开设此课程', 'warning')
                        else:
                            new_offering = CourseOffering(
                                course_id=course_id,
                                teacher_id=teacher_info.id,
                                semester=semester,
                                max_students=max_students_int,
                                current_students=0,
                                classroom=classroom,
                                time_slot=time_slot
                            )
                            
                            db.session.add(new_offering)
                            db.session.commit()
                            
                            flash(f'成功开设课程：{course.course_name}', 'success')
                            return redirect(url_for('teacher.courses'))
            except ValueError:
                flash('最大选课人数必须是有效的数字', 'danger')
    
    return render_template('teacher/add_course.html', courses=all_courses)

@teacher.route('/edit_course/<int:offering_id>', methods=['GET', 'POST'])
@login_required
def edit_course(offering_id):
    if current_user.role != 'teacher':
        flash('您没有权限访问此页面', 'danger')
        return redirect(url_for('main.index'))
    
    teacher_info = Teacher.query.filter_by(user_id=current_user.id).first()
    offering = CourseOffering.query.get_or_404(offering_id)
    
    if offering.teacher_id != teacher_info.id:
        flash('您没有权限编辑此课程', 'danger')
        return redirect(url_for('teacher.courses'))
    
    course = offering.course
    
    if request.method == 'POST':
        max_students = request.form.get('max_students')
        classroom = request.form.get('classroom')
        time_slot = request.form.get('time_slot')
        
        try:
            if max_students:
                max_students_int = int(max_students)
                if max_students_int < 1:
                    flash('最大选课人数必须大于0', 'danger')
                elif max_students_int < offering.current_students:
                    flash(f'最大选课人数不能小于当前已选人数 ({offering.current_students}人)', 'danger')
                else:
                    offering.max_students = max_students_int
                    if classroom:
                        offering.classroom = classroom
                    if time_slot:
                        offering.time_slot = time_slot
                    
                    db.session.commit()
                    flash('课程信息更新成功', 'success')
                    return redirect(url_for('teacher.courses'))
            else:
                if classroom:
                    offering.classroom = classroom
                if time_slot:
                    offering.time_slot = time_slot
                
                db.session.commit()
                flash('课程信息更新成功', 'success')
                return redirect(url_for('teacher.courses'))
        except ValueError:
            flash('最大选课人数必须是有效的数字', 'danger')
    
    return render_template('teacher/edit_course.html',
                           offering=offering,
                           course=course)

@teacher.route('/delete_course/<int:offering_id>', methods=['POST'])
@login_required
def delete_course(offering_id):
    if current_user.role != 'teacher':
        flash('您没有权限执行此操作', 'danger')
        return redirect(url_for('main.index'))
    
    teacher_info = Teacher.query.filter_by(user_id=current_user.id).first()
    offering = CourseOffering.query.get_or_404(offering_id)
    
    if offering.teacher_id != teacher_info.id:
        flash('您没有权限删除此课程', 'danger')
        return redirect(url_for('teacher.courses'))
    
    all_enrollments = Enrollment.query.filter_by(offering_id=offering_id).count()
    
    if all_enrollments > 0:
        flash('该课程存在选课记录（包括已退选），无法删除。建议先清理相关数据。', 'danger')
        return redirect(url_for('teacher.courses'))
    
    course_name = offering.course.course_name
    
    db.session.delete(offering)
    db.session.commit()
    
    flash(f'成功删除课程：{course_name}', 'success')
    return redirect(url_for('teacher.courses'))

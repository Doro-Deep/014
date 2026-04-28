from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, Student, CourseOffering, Course, Teacher, Enrollment, Class, Major
from sqlalchemy import and_

student = Blueprint('student', __name__)

@student.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'student':
        flash('您没有权限访问此页面', 'danger')
        return redirect(url_for('main.index'))
    
    student_info = Student.query.filter_by(user_id=current_user.id).first()
    
    if not student_info:
        flash('学生信息不存在', 'danger')
        return redirect(url_for('main.index'))
    
    active_enrollments = Enrollment.query.filter_by(
        student_id=student_info.id, 
        status='active'
    ).all()
    
    enrolled_courses = []
    total_credits = 0
    
    for enrollment in active_enrollments:
        offering = enrollment.offering
        course = offering.course
        teacher = offering.teacher
        user = teacher.user
        
        enrolled_courses.append({
            'offering_id': offering.id,
            'course_code': course.course_code,
            'course_name': course.course_name,
            'credits': course.credits,
            'teacher_name': user.name,
            'classroom': offering.classroom,
            'time_slot': offering.time_slot,
            'semester': offering.semester,
            'enrollment_time': enrollment.enrollment_time
        })
        total_credits += float(course.credits)
    
    class_info = student_info.class_info
    major_info = class_info.major
    
    return render_template('student/dashboard.html',
                           student_info=student_info,
                           class_info=class_info,
                           major_info=major_info,
                           enrolled_courses=enrolled_courses,
                           total_credits=total_credits)

@student.route('/courses')
@login_required
def courses():
    if current_user.role != 'student':
        flash('您没有权限访问此页面', 'danger')
        return redirect(url_for('main.index'))
    
    student_info = Student.query.filter_by(user_id=current_user.id).first()
    
    semester = request.args.get('semester', '2024-2025-1')
    
    offerings = CourseOffering.query.filter_by(semester=semester).all()
    
    available_courses = []
    for offering in offerings:
        course = offering.course
        teacher = offering.teacher
        user = teacher.user
        
        is_enrolled = Enrollment.query.filter_by(
            student_id=student_info.id,
            offering_id=offering.id,
            status='active'
        ).first() is not None
        
        is_full = offering.current_students >= offering.max_students
        
        available_courses.append({
            'offering_id': offering.id,
            'course_code': course.course_code,
            'course_name': course.course_name,
            'credits': course.credits,
            'hours': course.hours,
            'teacher_name': user.name,
            'classroom': offering.classroom,
            'time_slot': offering.time_slot,
            'semester': offering.semester,
            'max_students': offering.max_students,
            'current_students': offering.current_students,
            'is_enrolled': is_enrolled,
            'is_full': is_full
        })
    
    return render_template('student/courses.html',
                           courses=available_courses,
                           current_semester=semester)

@student.route('/enroll/<int:offering_id>', methods=['POST'])
@login_required
def enroll(offering_id):
    if current_user.role != 'student':
        flash('您没有权限执行此操作', 'danger')
        return redirect(url_for('main.index'))
    
    student_info = Student.query.filter_by(user_id=current_user.id).first()
    offering = CourseOffering.query.get_or_404(offering_id)
    
    existing_enrollment = Enrollment.query.filter_by(
        student_id=student_info.id,
        offering_id=offering_id,
        status='active'
    ).first()
    
    if existing_enrollment:
        flash('您已选修该课程', 'warning')
        return redirect(url_for('student.courses'))
    
    if offering.current_students >= offering.max_students:
        flash('该课程已选满', 'danger')
        return redirect(url_for('student.courses'))
    
    new_enrollment = Enrollment(
        student_id=student_info.id,
        offering_id=offering_id,
        status='active'
    )
    
    offering.current_students += 1
    
    db.session.add(new_enrollment)
    db.session.commit()
    
    flash(f'成功选修课程：{offering.course.course_name}', 'success')
    return redirect(url_for('student.courses'))

@student.route('/drop/<int:offering_id>', methods=['POST'])
@login_required
def drop(offering_id):
    if current_user.role != 'student':
        flash('您没有权限执行此操作', 'danger')
        return redirect(url_for('main.index'))
    
    student_info = Student.query.filter_by(user_id=current_user.id).first()
    offering = CourseOffering.query.get_or_404(offering_id)
    
    enrollment = Enrollment.query.filter_by(
        student_id=student_info.id,
        offering_id=offering_id,
        status='active'
    ).first()
    
    if not enrollment:
        flash('您未选修该课程', 'warning')
        return redirect(url_for('student.my_courses'))
    
    enrollment.status = 'dropped'
    offering.current_students -= 1
    
    db.session.commit()
    
    flash(f'成功退选课程：{offering.course.course_name}', 'success')
    return redirect(url_for('student.my_courses'))

@student.route('/my_courses')
@login_required
def my_courses():
    if current_user.role != 'student':
        flash('您没有权限访问此页面', 'danger')
        return redirect(url_for('main.index'))
    
    student_info = Student.query.filter_by(user_id=current_user.id).first()
    
    active_enrollments = Enrollment.query.filter_by(
        student_id=student_info.id, 
        status='active'
    ).all()
    
    enrolled_courses = []
    total_credits = 0
    
    for enrollment in active_enrollments:
        offering = enrollment.offering
        course = offering.course
        teacher = offering.teacher
        user = teacher.user
        
        enrolled_courses.append({
            'offering_id': offering.id,
            'course_code': course.course_code,
            'course_name': course.course_name,
            'credits': course.credits,
            'hours': course.hours,
            'teacher_name': user.name,
            'classroom': offering.classroom,
            'time_slot': offering.time_slot,
            'semester': offering.semester,
            'enrollment_time': enrollment.enrollment_time
        })
        total_credits += float(course.credits)
    
    return render_template('student/my_courses.html',
                           courses=enrolled_courses,
                           total_credits=total_credits)

@student.route('/schedule')
@login_required
def schedule():
    if current_user.role != 'student':
        flash('您没有权限访问此页面', 'danger')
        return redirect(url_for('main.index'))
    
    student_info = Student.query.filter_by(user_id=current_user.id).first()
    
    semester = request.args.get('semester', '2024-2025-1')
    
    active_enrollments = Enrollment.query.filter_by(
        student_id=student_info.id, 
        status='active'
    ).all()
    
    schedule_data = [[None for _ in range(5)] for _ in range(6)]
    
    day_map = {'周一': 0, '周二': 1, '周三': 2, '周四': 3, '周五': 4}
    
    for enrollment in active_enrollments:
        offering = enrollment.offering
        course = offering.course
        teacher = offering.teacher
        user = teacher.user
        
        if offering.semester != semester:
            continue
        
        time_slots = offering.time_slot.split(',')
        
        for slot in time_slots:
            slot = slot.strip()
            parts = slot.split('第')
            if len(parts) < 2:
                continue
            
            day = parts[0]
            period_str = parts[1].split('节')[0]
            
            period_range = period_str.split('-')
            if len(period_range) < 1:
                continue
            
            start_period = int(period_range[0])
            end_period = int(period_range[-1]) if len(period_range) > 1 else start_period
            
            if day in day_map:
                col = day_map[day]
                row = start_period - 1
                
                schedule_data[row][col] = {
                    'course_name': course.course_name,
                    'teacher': user.name,
                    'classroom': offering.classroom,
                    'credits': course.credits,
                    'span': end_period - start_period + 1
                }
    
    week_days = ['周一', '周二', '周三', '周四', '周五']
    periods = ['第1-2节', '第3-4节', '第5-6节', '第7-8节', '第9-10节', '第11-12节']
    
    return render_template('student/schedule.html',
                           schedule_data=schedule_data,
                           week_days=week_days,
                           periods=periods,
                           current_semester=semester)

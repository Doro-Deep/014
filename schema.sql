-- 大学生选课管理系统数据库设计
-- 创建数据库
CREATE DATABASE IF NOT EXISTS course_selection_system DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE course_selection_system;

-- 用户表
CREATE TABLE IF NOT EXISTS users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    role ENUM('student', 'teacher', 'admin') NOT NULL,
    name VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 专业表
CREATE TABLE IF NOT EXISTS majors (
    id INT PRIMARY KEY AUTO_INCREMENT,
    major_code VARCHAR(20) NOT NULL UNIQUE,
    major_name VARCHAR(100) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 班级表
CREATE TABLE IF NOT EXISTS classes (
    id INT PRIMARY KEY AUTO_INCREMENT,
    class_code VARCHAR(20) NOT NULL UNIQUE,
    class_name VARCHAR(50) NOT NULL,
    major_id INT NOT NULL,
    grade INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (major_id) REFERENCES majors(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 学生信息表
CREATE TABLE IF NOT EXISTS students (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL UNIQUE,
    student_id VARCHAR(20) NOT NULL UNIQUE,
    class_id INT NOT NULL,
    gender ENUM('男', '女') NOT NULL,
    phone VARCHAR(20),
    email VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 教师信息表
CREATE TABLE IF NOT EXISTS teachers (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL UNIQUE,
    teacher_id VARCHAR(20) NOT NULL UNIQUE,
    title VARCHAR(50) NOT NULL,
    department VARCHAR(100) NOT NULL,
    gender ENUM('男', '女') NOT NULL,
    phone VARCHAR(20),
    email VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 课程表
CREATE TABLE IF NOT EXISTS courses (
    id INT PRIMARY KEY AUTO_INCREMENT,
    course_code VARCHAR(20) NOT NULL UNIQUE,
    course_name VARCHAR(100) NOT NULL,
    credits DECIMAL(3,1) NOT NULL,
    hours INT NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 开课表（教师开设的具体课程）
CREATE TABLE IF NOT EXISTS course_offerings (
    id INT PRIMARY KEY AUTO_INCREMENT,
    course_id INT NOT NULL,
    teacher_id INT NOT NULL,
    semester VARCHAR(20) NOT NULL,
    max_students INT NOT NULL DEFAULT 50,
    current_students INT NOT NULL DEFAULT 0,
    classroom VARCHAR(50),
    time_slot VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
    FOREIGN KEY (teacher_id) REFERENCES teachers(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 选课表
CREATE TABLE IF NOT EXISTS enrollments (
    id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT NOT NULL,
    offering_id INT NOT NULL,
    enrollment_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status ENUM('active', 'dropped') NOT NULL DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    FOREIGN KEY (offering_id) REFERENCES course_offerings(id) ON DELETE CASCADE,
    UNIQUE KEY unique_enrollment (student_id, offering_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 插入示例数据

-- 管理员
INSERT INTO users (username, password, role, name) VALUES 
('admin', 'scrypt:32768:8:1$t8XQ2Bm3$a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p7', 'admin', '系统管理员');

-- 专业数据
INSERT INTO majors (major_code, major_name, description) VALUES 
('CS', '计算机科学与技术', '培养掌握计算机科学与技术基础理论和专业知识的高级专门人才'),
('SE', '软件工程', '培养具备软件工程基础理论和专业知识的高级工程技术人才'),
('EE', '电子信息工程', '培养电子信息工程领域的高级技术人才');

-- 班级数据
INSERT INTO classes (class_code, class_name, major_id, grade) VALUES 
('CS202101', '计算机2101班', 1, 2021),
('CS202102', '计算机2102班', 1, 2021),
('SE202101', '软件2101班', 2, 2021),
('EE202101', '电子2101班', 3, 2021);

-- 课程数据
INSERT INTO courses (course_code, course_name, credits, hours, description) VALUES 
('CS101', '高等数学', 5.0, 80, '高等数学是理工科专业的重要基础课程，主要内容包括函数、极限、微积分等'),
('CS102', '程序设计基础', 4.0, 64, '培养学生的编程思维和基本编程能力'),
('CS103', '数据结构', 3.5, 56, '学习各种数据结构的基本概念和操作'),
('CS104', '数据库原理', 3.0, 48, '学习数据库的基本原理和SQL语言'),
('CS105', '计算机网络', 3.0, 48, '学习计算机网络的基本原理和协议'),
('CS106', '操作系统', 3.5, 56, '学习操作系统的基本原理和实现');

-- 教师用户
INSERT INTO users (username, password, role, name) VALUES 
('teacher1', 'scrypt:32768:8:1$t8XQ2Bm3$a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p7', 'teacher', '张教授'),
('teacher2', 'scrypt:32768:8:1$t8XQ2Bm3$a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p7', 'teacher', '李副教授'),
('teacher3', 'scrypt:32768:8:1$t8XQ2Bm3$a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p7', 'teacher', '王讲师');

-- 教师信息
INSERT INTO teachers (user_id, teacher_id, title, department, gender, phone, email) VALUES 
(2, 'T2021001', '教授', '计算机学院', '男', '13800138001', 'zhang@university.edu'),
(3, 'T2021002', '副教授', '计算机学院', '女', '13800138002', 'li@university.edu'),
(4, 'T2021003', '讲师', '计算机学院', '男', '13800138003', 'wang@university.edu');

-- 学生用户
INSERT INTO users (username, password, role, name) VALUES 
('student1', 'scrypt:32768:8:1$t8XQ2Bm3$a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p7', 'student', '张三'),
('student2', 'scrypt:32768:8:1$t8XQ2Bm3$a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p7', 'student', '李四'),
('student3', 'scrypt:32768:8:1$t8XQ2Bm3$a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p7', 'student', '王五');

-- 学生信息
INSERT INTO students (user_id, student_id, class_id, gender, phone, email) VALUES 
(5, 'S2021001', 1, '男', '13900139001', 'zhangsan@university.edu'),
(6, 'S2021002', 1, '女', '13900139002', 'lisi@university.edu'),
(7, 'S2021003', 2, '男', '13900139003', 'wangwu@university.edu');

-- 开课信息（2024-2025学年第一学期）
INSERT INTO course_offerings (course_id, teacher_id, semester, max_students, current_students, classroom, time_slot) VALUES 
(1, 1, '2024-2025-1', 50, 0, '教学楼A101', '周一第1-2节,周三第3-4节'),
(2, 2, '2024-2025-1', 50, 0, '教学楼A102', '周二第1-2节,周四第3-4节'),
(3, 3, '2024-2025-1', 40, 0, '教学楼A103', '周一第5-6节,周五第1-2节'),
(4, 1, '2024-2025-1', 40, 0, '教学楼A104', '周三第5-6节,周五第3-4节'),
(5, 2, '2024-2025-1', 50, 0, '教学楼A105', '周二第5-6节,周四第5-6节'),
(6, 3, '2024-2025-1', 40, 0, '教学楼A106', '周三第1-2节,周五第5-6节');

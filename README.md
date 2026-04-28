# 大学生选课管理系统

基于 Python Flask + HTML + CSS + MySQL 开发的大学生在线选课系统，以"基础实用"为核心，不添加过度复杂功能。

## 项目概述

本系统实现了大学生选课管理的核心功能，包括：
- 学生端：登录后自主选课、退课，查看已选课程和个人课表
- 教师端：管理自身开课信息，查看选课学生名单
- 管理员端：维护专业、班级、课程、学生、教师等基础信息

## 技术栈

- **后端框架**: Flask 3.0
- **数据库**: MySQL
- **ORM**: SQLAlchemy
- **前端**: HTML + CSS (原生)
- **用户认证**: Flask-Login

## 项目结构

```
course_selection_system/
├── app.py                  # 主应用入口
├── config.py               # 配置文件
├── models.py               # 数据库模型
├── schema.sql              # 数据库初始化脚本
├── requirements.txt        # Python依赖
├── blueprints/             # 蓝图模块
│   ├── __init__.py
│   ├── auth.py             # 认证模块
│   ├── student.py          # 学生模块
│   ├── teacher.py          # 教师模块
│   └── admin.py            # 管理员模块
├── templates/              # HTML模板
│   ├── base.html           # 基础模板
│   ├── index.html          # 首页
│   ├── auth/               # 认证页面
│   │   ├── login.html
│   │   └── change_password.html
│   ├── student/            # 学生页面
│   │   ├── dashboard.html
│   │   ├── courses.html
│   │   ├── my_courses.html
│   │   └── schedule.html
│   ├── teacher/            # 教师页面
│   │   ├── dashboard.html
│   │   ├── courses.html
│   │   ├── course_students.html
│   │   ├── add_course.html
│   │   └── edit_course.html
│   └── admin/              # 管理员页面
│       ├── dashboard.html
│       ├── majors.html
│       ├── add_major.html
│       ├── edit_major.html
│       ├── classes.html
│       ├── add_class.html
│       ├── edit_class.html
│       ├── courses.html
│       ├── add_course.html
│       ├── edit_course.html
│       ├── students.html
│       ├── add_student.html
│       ├── teachers.html
│       └── add_teacher.html
└── static/                 # 静态文件
    └── css/
        └── style.css       # 样式文件
```

## 数据库设计

### 数据表结构

1. **users** - 用户表
   - id: 主键
   - username: 用户名（唯一）
   - password: 密码（加密存储）
   - role: 角色（student/teacher/admin）
   - name: 姓名

2. **majors** - 专业表
   - id: 主键
   - major_code: 专业代码
   - major_name: 专业名称
   - description: 描述

3. **classes** - 班级表
   - id: 主键
   - class_code: 班级代码
   - class_name: 班级名称
   - major_id: 所属专业
   - grade: 年级

4. **students** - 学生信息表
   - id: 主键
   - user_id: 关联用户表
   - student_id: 学号
   - class_id: 所属班级
   - gender: 性别
   - phone: 电话
   - email: 邮箱

5. **teachers** - 教师信息表
   - id: 主键
   - user_id: 关联用户表
   - teacher_id: 工号
   - title: 职称
   - department: 院系
   - gender: 性别
   - phone: 电话
   - email: 邮箱

6. **courses** - 课程表
   - id: 主键
   - course_code: 课程代码
   - course_name: 课程名称
   - credits: 学分
   - hours: 学时
   - description: 描述

7. **course_offerings** - 开课表
   - id: 主键
   - course_id: 关联课程
   - teacher_id: 关联教师
   - semester: 学期
   - max_students: 最大选课人数
   - current_students: 当前选课人数
   - classroom: 教室
   - time_slot: 上课时间

8. **enrollments** - 选课表
   - id: 主键
   - student_id: 关联学生
   - offering_id: 关联开课
   - enrollment_time: 选课时间
   - status: 状态（active/dropped）

## 环境配置

### 1. 环境要求

- Python 3.8+
- MySQL 5.7+
- pip (Python包管理器)

### 2. 安装步骤

#### 步骤1: 克隆或下载项目

将项目文件下载到本地目录。

#### 步骤2: 创建Python虚拟环境（推荐）

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

#### 步骤3: 安装依赖

```bash
pip install -r requirements.txt
```

#### 步骤4: 配置MySQL数据库

1. 创建数据库：

```sql
CREATE DATABASE course_selection_system DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

2. 修改配置文件 `config.py` 中的数据库连接信息：

```python
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://用户名:密码@localhost:3306/course_selection_system'
```

将 `用户名` 和 `密码` 替换为您的MySQL用户名和密码。

#### 步骤5: 初始化数据库

方法一：使用提供的SQL脚本

在MySQL中执行 `schema.sql` 文件：

```bash
mysql -u root -p course_selection_system < schema.sql
```

方法二：让Flask自动创建表

运行应用时会自动创建数据表，但需要手动插入初始数据。

### 3. 运行项目

```bash
python app.py
```

启动成功后，访问 http://localhost:5000 即可使用系统。

## 使用指南

### 测试账号

系统默认提供以下测试账号（密码可任意输入，实际使用请修改密码）：

| 角色 | 用户名 | 密码 | 说明 |
|------|--------|------|------|
| 管理员 | admin | 任意 | 系统管理员 |
| 学生 | student1 | 任意 | 测试学生账号 |
| 学生 | student2 | 任意 | 测试学生账号 |
| 学生 | student3 | 任意 | 测试学生账号 |
| 教师 | teacher1 | 任意 | 测试教师账号 |
| 教师 | teacher2 | 任意 | 测试教师账号 |
| 教师 | teacher3 | 任意 | 测试教师账号 |

### 学生功能使用说明

1. **登录系统**
   - 在登录页面选择角色为"学生"
   - 输入用户名和密码登录

2. **浏览可选课程**
   - 点击导航栏"课程列表"
   - 可按学期筛选课程
   - 查看课程的学分、学时、教师、时间等信息

3. **选课操作**
   - 在课程列表中找到想要选修的课程
   - 点击"选课"按钮
   - 确认后完成选课

4. **退课操作**
   - 点击导航栏"已选课程"
   - 找到想要退选的课程
   - 点击"退课"按钮
   - 确认后完成退课

5. **查看课表**
   - 点击导航栏"我的课表"
   - 可按学期查看个人课表
   - 以表格形式展示每周课程安排

### 教师功能使用说明

1. **登录系统**
   - 在登录页面选择角色为"教师"
   - 输入用户名和密码登录

2. **查看我的课程**
   - 点击导航栏"我的课程"
   - 查看自己开设的所有课程
   - 可按学期筛选

3. **查看选课学生**
   - 在课程列表中点击"学生名单"
   - 查看选修该课程的所有学生信息

4. **添加新课程**
   - 点击导航栏"添加课程"
   - 选择已有的课程
   - 填写学期、上课时间、教室等信息
   - 提交完成开课

5. **编辑课程信息**
   - 在课程列表中点击"编辑"
   - 修改上课时间、教室、选课人数限制等
   - 提交保存修改

### 管理员功能使用说明

1. **登录系统**
   - 在登录页面选择角色为"管理员"
   - 输入用户名和密码登录

2. **专业管理**
   - 点击导航栏"专业管理"
   - 查看、添加、编辑、删除专业信息
   - 注意：有班级关联的专业无法删除

3. **班级管理**
   - 点击导航栏"班级管理"
   - 查看、添加、编辑、删除班级信息
   - 添加班级时需要选择所属专业
   - 注意：有学生关联的班级无法删除

4. **课程管理**
   - 点击导航栏"课程管理"
   - 查看、添加、编辑、删除课程基础信息
   - 课程信息包括：课程代码、名称、学分、学时等
   - 注意：有开课记录的课程无法删除

5. **学生管理**
   - 点击导航栏"学生管理"
   - 查看所有学生信息
   - 添加新学生（同时创建用户账号）

6. **教师管理**
   - 点击导航栏"教师管理"
   - 查看所有教师信息
   - 添加新教师（同时创建用户账号）

## 常见问题

### 1. 数据库连接失败

检查：
- MySQL服务是否启动
- 用户名密码是否正确
- 数据库是否已创建
- 端口是否正确（默认3306）

### 2. 导入依赖失败

尝试：
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. 页面样式不显示

检查：
- static/css/style.css 文件是否存在
- 浏览器是否缓存了旧文件（尝试Ctrl+F5刷新）

### 4. 测试账号无法登录

检查：
- 是否执行了 schema.sql 初始化数据
- 数据库中是否有用户数据
- 角色选择是否正确

## 开发说明

### 密码加密

系统使用 Werkzeug 的 `generate_password_hash` 和 `check_password_hash` 进行密码加密存储和验证。

### 权限控制

使用 `@login_required` 装饰器保护需要登录的路由，使用自定义的 `@role_required` 装饰器控制角色权限。

### 蓝图结构

系统采用蓝图（Blueprint）模块化设计，各功能模块独立：
- auth: 用户认证
- student: 学生功能
- teacher: 教师功能
- admin: 管理员功能

## 扩展建议

如需扩展功能，可考虑：

1. **成绩管理**：添加成绩录入和查询功能
2. **选课时间限制**：设置选课开始和结束时间
3. **课程冲突检测**：选课时间冲突自动检测
4. **选课优先级**：按专业、年级设置选课优先级
5. **通知系统**：添加选课通知、课程变动通知
6. **数据导出**：课程表、学生名单导出为Excel
7. **日志记录**：操作日志记录和查询

## 许可证

本项目仅供学习和课程设计使用。

---

**如有问题，请查看代码注释或联系开发人员。**

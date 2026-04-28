from flask import Flask, render_template, redirect, url_for
from flask_login import LoginManager, current_user
from config import config, get_config_name
from models import db, User
import os
import importlib
import pkgutil

def register_blueprints(app):
    blueprint_package = 'blueprints'
    
    try:
        package = importlib.import_module(blueprint_package)
        
        for finder, module_name, is_pkg in pkgutil.iter_modules(package.__path__):
            if not is_pkg:
                full_module_name = f'{blueprint_package}.{module_name}'
                module = importlib.import_module(full_module_name)
                
                for attr_name in dir(module):
                    attr = getattr(module, attr_name)
                    
                    if isinstance(attr, type(app)):
                        continue
                    
                    if hasattr(attr, 'name') and hasattr(attr, 'url_prefix'):
                        if hasattr(attr, 'routes') and callable(getattr(attr, 'routes', None)):
                            try:
                                url_prefix = f'/{attr.name}' if attr.name != 'main' else ''
                                
                                existing_blueprint = app.blueprints.get(attr.name)
                                if existing_blueprint is None:
                                    app.register_blueprint(attr, url_prefix=url_prefix)
                            except Exception:
                                pass
    except ImportError:
        register_blueprints_fixed(app)

def register_blueprints_fixed(app):
    from blueprints.auth import auth as auth_blueprint
    app.register_blueprint(auth_blueprint, url_prefix='/auth')
    
    from blueprints.student import student as student_blueprint
    app.register_blueprint(student_blueprint, url_prefix='/student')
    
    from blueprints.teacher import teacher as teacher_blueprint
    app.register_blueprint(teacher_blueprint, url_prefix='/teacher')
    
    from blueprints.admin import admin as admin_blueprint
    app.register_blueprint(admin_blueprint, url_prefix='/admin')

def create_app(config_name=None):
    if config_name is None:
        config_name = get_config_name()
    
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    config[config_name].init_app(app)
    
    db.init_app(app)
    
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = '请先登录以访问此页面'
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    register_blueprints_fixed(app)
    
    @app.route('/')
    def index():
        if current_user.is_authenticated:
            if current_user.role == 'student':
                return redirect(url_for('student.dashboard'))
            elif current_user.role == 'teacher':
                return redirect(url_for('teacher.dashboard'))
            elif current_user.role == 'admin':
                return redirect(url_for('admin.dashboard'))
        return render_template('index.html')
    
    @app.before_request
    def init_db():
        if not hasattr(app, '_db_initialized'):
            with app.app_context():
                db.create_all()
                app._db_initialized = True
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=app.config.get('DEBUG', False), host='0.0.0.0', port=5000)

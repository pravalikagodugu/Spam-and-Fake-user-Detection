from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required
from .models import ActivityLog, AdminCred, User
from . import db
from werkzeug.security import check_password_hash
from .ml.train_spam import train_best_spam_model
from .ml.train_fake import train_best_fake_model
from .ml.model_utils import load_spam_model, load_fake_model

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

def require_admin(password):
    cred = AdminCred.query.first()
    return check_password_hash(cred.password_hash, password) if cred else False

@admin_bp.route('/', methods=['GET', 'POST'])
def dashboard():
    users_count = User.query.count()
    logins = ActivityLog.query.filter(ActivityLog.action=='login').count()
    logs = ActivityLog.query.order_by(ActivityLog.created_at.desc()).limit(20).all()
    return render_template('admin/dashboard.html', users_count=users_count, logins=logins, logs=logs)

@admin_bp.route('/train/spam', methods=['POST'])
def admin_train_spam():
    password = request.form.get('admin_password', '')
    if not require_admin(password):
        return jsonify({'ok': False, 'error': 'Invalid admin password'}), 403
    model_name, acc = train_best_spam_model() # type: ignore
    return jsonify({'ok': True, 'model': model_name, 'accuracy': round(acc, 4)})

@admin_bp.route('/train/fake', methods=['POST'])
def admin_train_fake():
    password = request.form.get('admin_password', '')
    if not require_admin(password):
        return jsonify({'ok': False, 'error': 'Invalid admin password'}), 403
    model_name, acc = train_best_fake_model()
    return jsonify({'ok': True, 'model': model_name, 'accuracy': round(acc, 4)})

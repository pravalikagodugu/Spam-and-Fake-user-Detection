from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from .models import ActivityLog
from . import db
from .ml.model_utils import load_spam_model, load_fake_model, ensure_models

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    return render_template('index.html')

@main_bp.route('/dashboard')
@login_required
def user_dashboard():
    ensure_models()
    return render_template('user/dashboard.html')

@main_bp.route('/predict/spam', methods=['POST'])
@login_required
def predict_spam():
    text = request.form.get('message', '').strip()
    model, vectorizer, model_name, acc = load_spam_model()
    if not text:
        return jsonify({'ok': False, 'error': 'No message provided'}), 400
    X = vectorizer.transform([text])
    pred = model.predict(X)[0]
    label = 'Spam' if pred == 1 else 'Not Spam'

    # ✅ log action
    log = ActivityLog(
        user_id=current_user.id,
        username=current_user.username,
        action='predict_spam',
        details=f'label={label}'
    )
    db.session.add(log)
    db.session.commit()

    return jsonify({'ok': True, 'label': label, 'model': model_name, 'accuracy': acc})

@main_bp.route('/predict/fake', methods=['POST'])
@login_required
def predict_fake():
    from .ml.model_utils import expected_fake_features
    model, scaler, model_name, acc = load_fake_model()

    if 'file' in request.files and request.files['file'].filename:
        import pandas as pd
        f = request.files['file']
        df = pd.read_csv(f.stream)  # ✅ fix for FileStorage issue

        missing = [c for c in expected_fake_features if c not in df.columns]
        if missing:
            return jsonify({'ok': False, 'error': f'Missing columns: {missing}'}), 400

        X = scaler.transform(df[expected_fake_features])
        preds = model.predict(X).tolist()

        log = ActivityLog(
            user_id=current_user.id,
            username=current_user.username,
            action='predict_fake_batch',
            details=f'rows={len(df)}'
        )
        db.session.add(log)
        db.session.commit()

        return jsonify({'ok': True, 'predictions': preds, 'model': model_name, 'accuracy': acc})

    else:
        try:
            values = [float(request.form.get(k, 0)) for k in expected_fake_features]
        except ValueError:
            return jsonify({'ok': False, 'error': 'All feature values must be numeric.'}), 400

        import numpy as np
        X = scaler.transform([values])
        pred = int(model.predict(X)[0])
        label = 'Fake User' if pred == 1 else 'Genuine User'

        log = ActivityLog(
            user_id=current_user.id,
            username=current_user.username,
            action='predict_fake',
            details=f'label={label}'
        )
        db.session.add(log)
        db.session.commit()

        return jsonify({'ok': True, 'label': label, 'model': model_name, 'accuracy': acc})

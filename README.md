# Spam & Fake User Detection — Full Stack (Flask + ML)

## Quickstart
1. Place your datasets into `app/data/` as:
   - `spamdatasets.xlsx` — with columns like `message` (text) and `label` (0/1)
   - `train.xlsx` — with numeric features and a target column like `is_fake` (0/1)
2. Place background images into `app/static/images/`:
   - `bg-user.jpg`
   - `bg-admin.jpg`
3. Create virtual env and install:
   ```bash
   pip install -r requirements.txt
   ```
4. (Optional) copy `.env.example` to `.env` and fill `ADMIN_USERNAME`, `ADMIN_PASSWORD`, `SECRET_KEY`.
5. Run:
   ```bash
   python app.py
   ```
   - If admin credentials not in `.env`, you'll be prompted in terminal once.
6. Go to `http://localhost:5000`
   - Register and login as a user.
   - Admin dashboard at `/admin` shows users, logins, and activity.
   - Train buttons auto-select **highest-accuracy** model for *Spam* and *Fake User*.

### Notes
- Spam models tried: LogisticRegression, MultinomialNB, LinearSVC.
- Fake-user models tried: LogisticRegression, RandomForest, GradientBoosting, SVC (with scaling).
- All buttons have hover effects, bright blue theme, and backgrounds cover the full screen while scrolling.


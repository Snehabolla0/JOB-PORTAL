from flask import Flask, render_template, request, redirect, session, flash
from flask_sqlalchemy import SQLAlchemy
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "jobportal_secret_key"

# ---------------- DATABASE ----------------
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:Sneha%401312@localhost/jobdb'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ---------------- UPLOAD CONFIG ----------------
UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# ---------------- MODELS ----------------

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(50), nullable=False)
    resume = db.Column(db.String(100))

class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    company = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(300), nullable=False)

class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), nullable=False)
    job_id = db.Column(db.Integer, nullable=False)

# ---------------- HOME ----------------
@app.route('/')
def index():
    jobs = Job.query.all()
    return render_template('index.html', jobs=jobs)

# ---------------- REGISTER ----------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        user = User(
            username=request.form['username'],
            password=request.form['password']
        )
        db.session.add(user)
        db.session.commit()
        flash("Registered Successfully!")
        return redirect('/login')

    return render_template('register.html')

# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(
            username=request.form['username'],
            password=request.form['password']
        ).first()

        if user:
            session['user'] = user.username
            flash("Login Successful!")
            return redirect('/dashboard')
        else:
            flash("Invalid Credentials!")

    return render_template('login.html')

# ---------------- DASHBOARD ----------------
@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    if 'user' not in session:
        return redirect('/login')

    if request.method == 'POST':
        job = Job(
            title=request.form['title'],
            company=request.form['company'],
            description=request.form['description']
        )
        db.session.add(job)
        db.session.commit()
        flash("Job Added Successfully!")

    jobs = Job.query.all()
    return render_template('dashboard.html', jobs=jobs)

# ---------------- APPLY JOB ----------------
@app.route('/apply/<int:job_id>')
def apply(job_id):
    if 'user' not in session:
        return redirect('/login')

    application = Application(
        username=session['user'],
        job_id=job_id
    )
    db.session.add(application)
    db.session.commit()
    flash("Applied Successfully!")
    return redirect('/dashboard')

# ---------------- PROFILE + RESUME UPLOAD ----------------
@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'user' not in session:
        return redirect('/login')

    user = User.query.filter_by(username=session['user']).first()

    if request.method == 'POST':
        file = request.files['resume']

        if file and file.filename != "":
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)

            user.resume = filename
            db.session.commit()

            flash("Resume Uploaded Successfully!")

    applications = Application.query.filter_by(username=session['user']).all()

    return render_template('profile.html', user=user, apps=applications)

# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.pop('user', None)
    flash("Logged out successfully!")
    return redirect('/')

# ---------------- AUTO CREATE DB ----------------
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
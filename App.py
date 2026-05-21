from flask import Flask, render_template, request, redirect, session
import sqlite3
import os
import PyPDF2

app = Flask(__name__)
app.secret_key = "secret123"

# -------- FILE UPLOAD --------
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# -------- DATABASE --------
db = sqlite3.connect('database.db', check_same_thread=False)
cursor = db.cursor()

# -------- CREATE TABLES --------
cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT,
    password TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS results(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    career TEXT,
    logic INTEGER,
    creativity INTEGER,
    leadership INTEGER
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS leaderboard(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    points INTEGER
)
""")

db.commit()

# -------- HOME --------
@app.route('/')
def home():
    return redirect('/dashboard')

# -------- REGISTER --------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        cursor.execute(
            "INSERT INTO users(name,email,password) VALUES(?,?,?)",
            (name, email, password)
        )
        db.commit()

        return redirect('/login')

    return render_template('register.html')

# -------- LOGIN --------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        cursor.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        )
        user = cursor.fetchone()

        if user:
            session['user'] = user[1]
            return redirect('/dashboard')
        else:
            return "Invalid Login"

    return render_template('login.html')

# -------- DASHBOARD --------
@app.route('/dashboard')
def dashboard():
    return render_template(
        'dashboard.html',
        user=session.get('user', 'Guest'),
        logic=90,
        creativity=70,
        leadership=60,
        career="AI Engineer"
    )

# -------- RESUME --------
@app.route('/resume')
def resume():
    return render_template('resume.html')

# -------- RESUME ANALYZER --------
@app.route('/analyze_resume', methods=['POST'])
def analyze_resume():

    file = request.files['resume']
    path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(path)

    text = ""

    with open(path, 'rb') as f:
        reader = PyPDF2.PdfReader(f)
        for p in reader.pages:
            if p.extract_text():
                text += p.extract_text()

    skills = []
    if "Python" in text: skills.append("Python")
    if "Java" in text: skills.append("Java")
    if "SQL" in text: skills.append("SQL")

    missing = []
    if "Machine Learning" not in text: missing.append("Machine Learning")
    if "Data Science" not in text: missing.append("Data Science")

    return render_template(
        'resume_result.html',
        skills=skills,
        missing_skills=missing
    )

# -------- QUIZ --------
@app.route('/quiz')
def quiz():
    return render_template('quiz.html')

# -------- RESULT --------
@app.route('/result', methods=['POST'])
def result():

    q1 = request.form['q1']
    q2 = request.form['q2']
    q3 = request.form['q3']

    logic = (2 if q1 == "yes" else 0)
    creativity = (2 if q2 == "yes" else 0)
    leadership = (2 if q3 == "yes" else 0)

    if logic > creativity and logic > leadership:
        career = "AI Engineer"
    elif creativity > logic:
        career = "UI/UX Designer"
    elif leadership > logic:
        career = "Product Manager"
    else:
        career = "Business Analyst"

    cursor.execute(
        "INSERT INTO results(username,career,logic,creativity,leadership) VALUES(?,?,?,?,?)",
        (session.get('user','guest'), career, logic, creativity, leadership)
    )
    db.commit()

    return render_template(
        'result.html',
        career=career,
        logic=logic,
        creativity=creativity,
        leadership=leadership
    )

# -------- LEADERBOARD --------
@app.route('/leaderboard')
def leaderboard():
    cursor.execute("SELECT * FROM leaderboard ORDER BY points DESC")
    data = cursor.fetchall()
    return render_template('leaderboard.html', data=data)

# -------- LOGOUT --------
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/login')

# -------- RUN --------
if __name__ == '__main__':
    app.run(debug=True)
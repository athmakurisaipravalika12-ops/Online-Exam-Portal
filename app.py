from flask import Flask, render_template_string, request, redirect, session, url_for
import sqlite3

app = Flask(__name__)
app.secret_key = "secretkey"


# ---------------- DATABASE ---------------- #

def init_db():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS questions(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        question TEXT,
        option1 TEXT,
        option2 TEXT,
        option3 TEXT,
        option4 TEXT,
        answer TEXT
    )
    """)

    conn.commit()

    # Insert sample questions only once
    cur.execute("SELECT * FROM questions")
    data = cur.fetchall()

    if len(data) == 0:
        questions = [
            ("What is Python?", "Snake", "Language", "Game", "Browser", "Language"),

            ("Who developed Python?", "James", "Dennis", "Guido", "Mark", "Guido"),

            ("Flask is a ?", "Framework", "Browser", "Database", "Game", "Framework")
        ]

        cur.executemany("""
        INSERT INTO questions
        (question, option1, option2, option3, option4, answer)
        VALUES (?, ?, ?, ?, ?, ?)
        """, questions)

        conn.commit()

    conn.close()


init_db()


# ---------------- HOME ---------------- #

@app.route('/')
def home():
    return render_template_string("""
    <h1>Online Exam Portal</h1>

    <a href='/register'>Register</a><br><br>
    <a href='/login'>Login</a>
    """)


# ---------------- REGISTER ---------------- #

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO users(username,password) VALUES (?,?)",
            (username, password)
        )

        conn.commit()
        conn.close()

        return redirect('/login')

    return render_template_string("""
    <h2>Register</h2>

    <form method='POST'>
        Username:<br>
        <input type='text' name='username'><br><br>

        Password:<br>
        <input type='password' name='password'><br><br>

        <input type='submit' value='Register'>
    </form>
    """)


# ---------------- LOGIN ---------------- #

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()

        cur.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        )

        user = cur.fetchone()

        conn.close()

        if user:
            session['user'] = username
            return redirect('/exam')
        else:
            return "Invalid Username or Password"

    return render_template_string("""
    <h2>Login</h2>

    <form method='POST'>
        Username:<br>
        <input type='text' name='username'><br><br>

        Password:<br>
        <input type='password' name='password'><br><br>

        <input type='submit' value='Login'>
    </form>
    """)


# ---------------- EXAM ---------------- #

@app.route('/exam')
def exam():

    if 'user' not in session:
        return redirect('/login')

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("SELECT * FROM questions")
    questions = cur.fetchall()

    conn.close()

    html = """
    <h1>Online Exam</h1>

    <h3 id="timer">60</h3>

    <form method='POST' action='/submit' id='examForm'>
    """

    for q in questions:

        html += f"""
        <h3>{q[1]}</h3>

        <input type='radio' name='{q[0]}' value='{q[2]}'> {q[2]} <br>
        <input type='radio' name='{q[0]}' value='{q[3]}'> {q[3]} <br>
        <input type='radio' name='{q[0]}' value='{q[4]}'> {q[4]} <br>
        <input type='radio' name='{q[0]}' value='{q[5]}'> {q[5]} <br><br>
        """

    html += """
    <input type='submit' value='Submit Exam'>
    </form>

    <script>
    let time = 60;

    setInterval(() => {

        time--;

        document.getElementById("timer").innerHTML =
        "Time Left: " + time;

        if(time <= 0){
            document.getElementById("examForm").submit();
        }

    }, 1000);
    </script>
    """

    return render_template_string(html)


# ---------------- SUBMIT ---------------- #

@app.route('/submit', methods=['POST'])
def submit():

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("SELECT * FROM questions")
    questions = cur.fetchall()

    conn.close()

    score = 0

    for q in questions:

        qid = str(q[0])

        correct_answer = q[6]

        user_answer = request.form.get(qid)

        if user_answer == correct_answer:
            score += 1

    return render_template_string(f"""
    <h1>Exam Finished</h1>

    <h2>Your Score: {score}/{len(questions)}</h2>

    <a href='/logout'>Logout</a>
    """)


# ---------------- LOGOUT ---------------- #

@app.route('/logout')
def logout():

    session.pop('user', None)

    return redirect('/')


# ---------------- RUN ---------------- #

if __name__ == '__main__':
    app.run(debug=True)
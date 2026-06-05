from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "task3_secret"

# Database Initialization
def init_db():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS students(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        department TEXT,
        age INTEGER
    )
    """)

    conn.commit()
    conn.close()

init_db()

# Register
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        password = generate_password_hash(
            request.form['password']
        )

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()

        try:
            cur.execute(
                "INSERT INTO users(username,password) VALUES(?,?)",
                (username,password)
            )
            conn.commit()

        except:
            return "Username already exists"

        finally:
            conn.close()

        return redirect('/')

    return render_template('register.html')

# Login
@app.route('/', methods=['GET','POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()

        cur.execute(
            "SELECT * FROM users WHERE username=?",
            (username,)
        )

        user = cur.fetchone()

        conn.close()

        if user and check_password_hash(user[2], password):

            session['user'] = username

            return redirect('/dashboard')

        return "Invalid Login"

    return render_template('login.html')

# Dashboard
@app.route('/dashboard')
def dashboard():

    if 'user' not in session:
        return redirect('/')

    return render_template('dashboard.html')

# View Students
@app.route('/students')
def students():

    if 'user' not in session:
        return redirect('/')

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("SELECT * FROM students")
    data = cur.fetchall()

    conn.close()

    return render_template(
        'students.html',
        students=data
    )

# Add Student
@app.route('/add_student', methods=['GET','POST'])
def add_student():

    if 'user' not in session:
        return redirect('/')

    if request.method == 'POST':

        name = request.form['name']
        department = request.form['department']
        age = request.form['age']

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()

        cur.execute(
            """
            INSERT INTO students
            (name,department,age)
            VALUES(?,?,?)
            """,
            (name,department,age)
        )

        conn.commit()
        conn.close()

        return redirect('/students')

    return render_template('add_student.html')

# Edit Student
@app.route('/edit_student/<int:id>',
methods=['GET','POST'])
def edit_student(id):

    if 'user' not in session:
        return redirect('/')

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    if request.method == 'POST':

        name = request.form['name']
        department = request.form['department']
        age = request.form['age']

        cur.execute("""
        UPDATE students
        SET name=?, department=?, age=?
        WHERE id=?
        """,
        (name,department,age,id))

        conn.commit()
        conn.close()

        return redirect('/students')

    cur.execute(
        "SELECT * FROM students WHERE id=?",
        (id,)
    )

    student = cur.fetchone()

    conn.close()

    return render_template(
        'edit_student.html',
        student=student
    )

# Delete Student
@app.route('/delete_student/<int:id>')
def delete_student(id):

    if 'user' not in session:
        return redirect('/')

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute(
        "DELETE FROM students WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/students')

# Logout
@app.route('/logout')
def logout():

    session.pop('user', None)

    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)
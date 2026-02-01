from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

def get_db():
    return sqlite3.connect("students.db")

# ---------- LOGIN ----------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        role = request.form["role"]
        username = request.form["username"]
        password = request.form["password"]

        # ADMIN
        if role == "admin":
            if username == "admin" and password == "admin123":
                session.clear()
                session["admin"] = True
                return redirect("/admin")
            return "Invalid admin credentials"

        # FACULTY
        if role == "faculty":
            db = get_db()
            cur = db.cursor()
            cur.execute("SELECT * FROM faculty WHERE username=? AND password=?", (username, password))
            faculty = cur.fetchone()
            db.close()

            if faculty:
                session.clear()
                session["faculty"] = True
                session["course"] = faculty[3]
                return redirect("/faculty")
            return "Invalid faculty credentials"

        # STUDENT
        if role == "student":
            db = get_db()
            cur = db.cursor()
            cur.execute("SELECT * FROM students WHERE student_id=? AND password=?", (username, password))
            student = cur.fetchone()
            db.close()

            if student:
                session.clear()
                session["student_id"] = student[1]
                return redirect("/student")
            return "Invalid student credentials"

    return render_template("login.html")

# ---------- ADMIN DASHBOARD ----------
@app.route("/admin", methods=["GET", "POST"])
def admin_dashboard():
    if "admin" not in session:
        return redirect("/")

    db = get_db()
    cur = db.cursor()

    if request.method == "POST":
        f = request.form

        total_scored = int(f["assignment_scored"]) + int(f["test1_scored"]) + int(f["test2_scored"]) + int(f["test3_scored"])
        total_possible = int(f["assignment_total"]) + int(f["test1_total"]) + int(f["test2_total"]) + int(f["test3_total"])
        average = round((total_scored / total_possible) * 100, 2)

        cur.execute("""
        INSERT INTO students 
        (student_id, name, password, course, attendance,
         assignment_scored, assignment_total,
         test1_scored, test1_total,
         test2_scored, test2_total,
         test3_scored, test3_total,
         total_scored, total_possible, average)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            f["student_id"], f["name"], f["password"], f["course"], f["attendance"],
            f["assignment_scored"], f["assignment_total"],
            f["test1_scored"], f["test1_total"],
            f["test2_scored"], f["test2_total"],
            f["test3_scored"], f["test3_total"],
            total_scored, total_possible, average
        ))
        db.commit()

    cur.execute("SELECT * FROM students")
    students = cur.fetchall()
    db.close()
    return render_template("admin_dashboard.html", students=students)

# ---------- FACULTY DASHBOARD ----------
@app.route("/faculty", methods=["GET", "POST"])
def faculty_dashboard():
    if "faculty" not in session:
        return redirect("/")

    course = session["course"]
    db = get_db()
    cur = db.cursor()

    if request.method == "POST":
        f = request.form

        total_scored = int(f["assignment_scored"]) + int(f["test1_scored"]) + int(f["test2_scored"]) + int(f["test3_scored"])
        total_possible = int(f["assignment_total"]) + int(f["test1_total"]) + int(f["test2_total"]) + int(f["test3_total"])
        average = round((total_scored / total_possible) * 100, 2)

        cur.execute("""
        UPDATE students SET
            assignment_scored=?, assignment_total=?,
            test1_scored=?, test1_total=?,
            test2_scored=?, test2_total=?,
            test3_scored=?, test3_total=?,
            total_scored=?, total_possible=?, average=?
        WHERE student_id=? AND course=?
        """, (
            f["assignment_scored"], f["assignment_total"],
            f["test1_scored"], f["test1_total"],
            f["test2_scored"], f["test2_total"],
            f["test3_scored"], f["test3_total"],
            total_scored, total_possible, average,
            f["student_id"], course
        ))
        db.commit()

    cur.execute("SELECT * FROM students WHERE course=?", (course,))
    students = cur.fetchall()
    db.close()
    return render_template("faculty_dashboard.html", students=students, course=course)

# ---------- STUDENT DASHBOARD ----------
@app.route("/student")
def student_dashboard():
    if "student_id" not in session:
        return redirect("/")

    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT * FROM students WHERE student_id=?", (session["student_id"],))
    student = cur.fetchone()
    db.close()
    return render_template("student_dashboard.html", student=student)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)

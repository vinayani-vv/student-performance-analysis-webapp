import sqlite3

conn = sqlite3.connect("students.db")
cur = conn.cursor()

# Faculty table
cur.execute("""
CREATE TABLE IF NOT EXISTS faculty (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT,
    course TEXT
)
""")

# Students table with scored & total for each test
cur.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT UNIQUE,
    name TEXT,
    password TEXT,
    course TEXT,
    attendance INTEGER,

    assignment_scored INTEGER,
    assignment_total INTEGER,

    test1_scored INTEGER,
    test1_total INTEGER,

    test2_scored INTEGER,
    test2_total INTEGER,

    test3_scored INTEGER,
    test3_total INTEGER,

    total_scored INTEGER,
    total_possible INTEGER,
    average REAL
)
""")

# Default faculty
cur.execute("INSERT OR IGNORE INTO faculty (username, password, course) VALUES ('arun_ai', '1234', 'AI')")
cur.execute("INSERT OR IGNORE INTO faculty (username, password, course) VALUES ('priya_dbms', '1234', 'DBMS')")

conn.commit()
conn.close()

print("✅ Fresh DB created with Scored/Total for each test")

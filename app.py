from flask import Flask, render_template, request, redirect
import mysql.connector
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

app = Flask(__name__)


# MySQL connection function
def get_db_connection():
    try:
        conn = mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME"),
            port=int(os.getenv("DB_PORT", 3306))
        )
        return conn
    except Exception as e:
        print("MySQL Connection Error:", e)
        return None


# Home page: list all students + search
@app.route("/", methods=["GET", "POST"])
def index():
    conn = get_db_connection()
    if not conn:
        return "<h1>Database connection failed.</h1>"

    cursor = conn.cursor(dictionary=True)

    search_query = ""
    if request.method == "POST":
        search_query = request.form.get("search", "").strip()
        sql = "SELECT * FROM student_data WHERE name LIKE %s OR email LIKE %s OR grade LIKE %s"
        cursor.execute(sql, (f"%{search_query}%", f"%{search_query}%", f"%{search_query}%"))
    else:
        cursor.execute("SELECT * FROM student_data")

    students = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template("index.html", students=students, search_query=search_query)


# Page to add new student
@app.route("/add")
def add_page():
    return render_template("add_student.html")


# Handle form submission to add student
@app.route("/add_student", methods=["POST"])
def add_student():
    form = request.form
    name = form.get("name")
    age = form.get("age")
    email = form.get("email")
    grade = form.get("grade")
    phone = form.get("phone")
    address = form.get("address")

    conn = get_db_connection()
    if not conn:
        return "<h1>Database connection failed.</h1>"

    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO student_data (name, age, email, grade, phone, address)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (name, age, email, grade, phone, address))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect("/")


# Delete student by ID
@app.route("/delete/<int:id>")
def delete_student(id):
    conn = get_db_connection()
    if not conn:
        return "<h1>Database connection failed.</h1>"

    cursor = conn.cursor()
    cursor.execute("DELETE FROM student_data WHERE id = %s", (id,))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect("/")


# Page to edit student
@app.route("/edit/<int:id>")
def edit_student(id):
    conn = get_db_connection()
    if not conn:
        return "<h1>Database connection failed.</h1>"

    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM student_data WHERE id = %s", (id,))
    student = cursor.fetchone()
    cursor.close()
    conn.close()

    if not student:
        return "<h1>Student not found.</h1>"
    return render_template("edit_student.html", student=student)


# Handle update submission
@app.route("/update_student/<int:id>", methods=["POST"])
def update_student(id):
    form = request.form
    name = form.get("name")
    age = form.get("age")
    email = form.get("email")
    grade = form.get("grade")
    phone = form.get("phone")
    address = form.get("address")

    conn = get_db_connection()
    if not conn:
        return "<h1>Database connection failed.</h1>"

    cursor = conn.cursor()
    cursor.execute("""
        UPDATE student_data
        SET name=%s, age=%s, email=%s, grade=%s, phone=%s, address=%s
        WHERE id=%s
    """, (name, age, email, grade, phone, address, id))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect("/")


# Quick test
@app.route("/test")
def test():
    return "<h1>Flask is working!</h1>"


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)

from flask import Flask , render_template, request, redirect, url_for, flash ,session
from config import get_connetion
from werkzeug.security import generate_password_hash ,check_password_hash
from functools import wraps

app = Flask(__name__)
app.secret_key = "my-flask-internship-project-batch-number_intern_111011011011011"

# Decorator to check user is logged in or not ?
def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect("/login")
        return f(*args, **kwargs)
    return wrapper



@app.context_processor
def get_all_subjects() :
    connection = get_connetion()

    # Correct SQL Query
    query: str = "SELECT * FROM subjects"

    # Create cursor object
    cursor = connection.cursor()

    # Execute SQL Query
    cursor.execute(query)

    # Fetch one record
    result = cursor.fetchall()
    print(result)

    return dict(subjects = result) 


@app.context_processor
def inject_current_loggedin_user():
    user = None

    if "user_id" in session:
        connection = get_connetion()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("SELECT * FROM users WHERE user_id = %s", (session["user_id"],))
        user = cursor.fetchone()

        cursor.close()
        connection.close()

    return dict(user=user)


def get_course_data(sub_id):

    connection = get_connetion()
    cursor = connection.cursor(dictionary=True)

    query = """
            SELECT 
                sub.subject_id,
                sub.name AS subject_name,
                sec.section_id,
                sec.title AS section_title,
                l.lesson_id,
                l.title AS lesson_title,
                l.content

            FROM subjects sub
            LEFT JOIN sections sec ON sub.subject_id = sec.subject_id
            LEFT JOIN lessons l ON l.section_id = sec.section_id
            WHERE sub.subject_id = %s
            ORDER BY sec.order_number, l.order_number
    """


    cursor.execute(query, (sub_id,))
    result = cursor.fetchall()

    sections = {}
    first_lesson = True
    subject_name = None

    for row in result:
        subject_name = row['subject_name']
        sec_id = row['section_id']

        if sec_id not in sections:
            sections[sec_id] = {
                "section_title": row['section_title'],
                "lessons": []
            }

        sections[sec_id]["lessons"].append({
            "lesson_id": row['lesson_id'],
            "lesson_title": row['lesson_title'],
            "content": row['content'],
            "active": first_lesson
        })

        first_lesson = False

    return subject_name, sections


@app.route("/course/<int:sub_id>")
def course_view(sub_id):

    subject_name, sections = get_course_data(sub_id)

    return render_template(
        "course.html",
        subject_name=subject_name,
        sections=sections
    )


@app.route("/")
def index_view() :
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register_view():
    if request.method == "POST":
        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password")

        if not all([first_name, last_name, email, password]):
            flash("All fields are required!", "danger")
            return render_template("register.html")

        hashed_password = generate_password_hash(password)

        connection = get_connetion()
        cursor = connection.cursor()

        cursor.execute("SELECT user_id FROM users WHERE email = %s", (email,))
        if cursor.fetchone():
            flash("Email already registered!", "warning")
            return render_template("register.html")

        cursor.execute("""
            INSERT INTO users (first_name, last_name, email, password)
            VALUES (%s, %s, %s, %s)
        """, (first_name, last_name, email, hashed_password))

        connection.commit()
        cursor.close()
        connection.close()

        flash("Registration successful. Please login.", "success")
        return redirect("/login")

    return render_template("register.html")



@app.route("/login", methods=["GET", "POST"])
def login_view():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password")

        connection = get_connetion()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()

        cursor.close()
        connection.close()

        if user and check_password_hash(user["password"], password):

            # Set session
            session["user_id"] = user["user_id"]
            session["user_name"] = user["first_name"]

            flash("Login successful!", "success")
            return redirect("/dashboard")

        flash("Invalid email or password!", "danger")

    return render_template("login.html")


@app.route("/dashboard")
@login_required
def dashboard_view():

    user_id = session["user_id"]

    connection = get_connetion()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT * FROM users WHERE user_id = %s", (user_id,))
    user = cursor.fetchone()

    cursor.close()
    connection.close()

    return render_template("dashboard.html", user=user)


@app.route("/logout")
def logout_view():
    session.clear()   # removes all session data
    flash("You have been logged out successfully.", "info")
    return redirect("/")


@app.route("/tutorial")
@login_required
def tutorial_view():
    return render_template("tutorials.html")

@app.route('/quize')
@login_required
def quize_view() :
    return render_template("quiz.html")


@app.route('/progress')
@login_required
def progress_view() :
    return render_template("progress.html")


@app.route('/my-courses')
@login_required
def my_courses_view() :
    return render_template("my-courses.html")


@app.route('/certificate')
@login_required
def certificate_view() :
    return render_template("certificates.html")


if __name__ == "__main__" :
    app.run(debug=True)
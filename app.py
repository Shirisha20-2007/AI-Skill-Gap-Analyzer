from flask import Flask, render_template, request, redirect, url_for, session, flash
import joblib
from dotenv import load_dotenv
import os
import requests
import json
import time
from google import genai

from werkzeug.security import generate_password_hash, check_password_hash
from database.db import get_db_connection

load_dotenv()

JSEARCH_API_KEY = os.getenv("JSEARCH_API_KEY")
JSEARCH_API_HOST = "jsearch.p.rapidapi.com"

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=GEMINI_API_KEY)

app = Flask(__name__)

model = joblib.load("ml_model/career_model.pkl")


app.secret_key = "skill_gap_secret_key"



def fetch_jobs(search_query, location="Bengaluru, Karnataka, India"):
    if not JSEARCH_API_KEY:
        print("JSearch API key is missing.")
        return None

    url = f"https://{JSEARCH_API_HOST}/search-v2"

    headers = {
        "X-RapidAPI-Key": JSEARCH_API_KEY,
        "X-RapidAPI-Host": JSEARCH_API_HOST
    }

    params = {
        "query": f"{search_query} jobs in {location}",
        "page": "1",
        "num_pages": "1",
        "country": "in"
    }

    try:
        response = requests.get(
            url,
            headers=headers,
            params=params,
            timeout=20
        )
        response.raise_for_status()

        result = response.json().get("data", {})

        if isinstance(result, dict):
            result = result.get("jobs", [])

        return result if isinstance(result, list) else []

    except (requests.RequestException, ValueError) as error:
        print("JSearch API error:", error)
        return None



def admin_required():
    if 'admin' not in session:
        return False
    return True


@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        # Basic validation
        if not name or not email or not password:
            flash("All fields are required.", "error")
            return redirect(url_for("register"))

        if len(password) < 6:
            flash("Password must contain at least 6 characters.")
            return redirect(url_for("register"))

        connection = get_db_connection()
        cursor = connection.cursor()

        # Check whether email already exists
        cursor.execute(
            "SELECT * FROM users WHERE email = %s",
            (email,)
        )

        existing_user = cursor.fetchone()

        if existing_user:
            cursor.close()
            connection.close()
            flash("Email already registered.", "error")
            return redirect(url_for("register"))

        # Hash password
        hashed_password = generate_password_hash(password)

        query = """
        INSERT INTO users (name, email, password)
        VALUES (%s, %s, %s)
        """

        cursor.execute(query, (name, email, hashed_password))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect('/confirmation')

    return render_template('register.html')


@app.route('/confirmation')
def confirmation():
    return render_template('confirmation.html')

@app.route("/select-career", methods=["POST"])
def select_career():

    if 'user' not in session:
        return redirect(url_for('login'))

    career_id = request.form["career_id"]

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
    UPDATE users
    SET career_id = %s
    WHERE email = %s
    """

    cursor.execute(query, (career_id, session["user"]))

    connection.commit()

    cursor.close()
    connection.close()

    flash("Career selected successfully!", "success")

    return redirect(url_for("careers"))


@app.route('/login', methods=['GET', 'POST'])
def login():
    try:
        if request.method == 'POST':

            email = request.form.get('email', '').strip()
            password = request.form.get('password', '')

            if not email or not password:
                return "Email and password are required."

            connection = get_db_connection()
            cursor = connection.cursor()

            query = """
            SELECT * FROM users
            WHERE email = %s
            """

            cursor.execute(query, (email,))
            user = cursor.fetchone()

            cursor.close()
            connection.close()

            if user and check_password_hash(user[3], password):
                session['user'] = email
                return redirect(url_for('student_dashboard'))

            else:
                flash("Invalid email or password.", "error")
                return redirect(url_for("login"))

        return render_template('login.html')

    except Exception as e:
        print("LOGIN ERROR:", repr(e), flush=True)
        raise


@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
        SELECT *
        FROM admins
        WHERE email = %s
        AND password = %s
        """

        cursor.execute(query, (email, password))

        admin = cursor.fetchone()

        cursor.close()
        connection.close()

        if admin:

            session['admin'] = admin['email']

            return redirect(url_for('admin_dashboard'))

        else:

            flash('Invalid admin email or password.')

    return render_template('admin_login.html')

@app.route('/admin_dashboard')
def admin_dashboard():

    if 'admin' not in session:
        return redirect(url_for('admin_login'))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
    SELECT 
        users.id,
        users.name,
        users.email,
        careers.career_name
    FROM users
    LEFT JOIN careers
        ON users.career_id = careers.career_id
    ORDER BY users.id DESC
    """

    cursor.execute(query)

    students = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'admin_dashboard.html',
        students=students
    )

@app.route('/admin_careers', methods=['GET', 'POST'])
def admin_careers():

    if 'admin' not in session:
        return redirect(url_for('admin_login'))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':

        career_name = request.form['career_name']
        career_description = request.form['career_description']

        query = """
        INSERT INTO careers (career_name, career_description)
        VALUES (%s, %s)
        """

        cursor.execute(
            query,
            (career_name, career_description)
        )

        connection.commit()

        flash('Career added successfully!')

    cursor.execute("""
        SELECT career_id, career_name, career_description
        FROM careers
        ORDER BY career_id DESC
    """)

    careers = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'admin_careers.html',
        careers=careers
    )


@app.route('/admin_skills', methods=['GET', 'POST'])
def admin_skills():

    if 'admin' not in session:
        return redirect(url_for('admin_login'))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':

        skill_name = request.form.get(
            'skill_name', ''
        ).strip()

        skill_description = request.form.get(
            'skill_description', ''
        ).strip()

        if not skill_name:
            flash('Please enter a skill name.')

        elif not skill_description:
            flash('Please enter a skill description.')

        else:
            cursor.execute("""
                SELECT skill_id
                FROM skills
                WHERE LOWER(skill_name) = LOWER(%s)
            """, (skill_name,))

            existing_skill = cursor.fetchone()

            if existing_skill:
                flash('This skill already exists.')

            else:
                cursor.execute("""
                    INSERT INTO skills
                    (skill_name, skill_description)
                    VALUES (%s, %s)
                """, (skill_name, skill_description))

                connection.commit()
                flash('Skill added successfully!')

        cursor.close()
        connection.close()

        return redirect(url_for('admin_skills'))

    cursor.execute("""
        SELECT skill_id, skill_name, skill_description
        FROM skills
        ORDER BY skill_id DESC
    """)

    skills = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'admin_skills.html',
        skills=skills
    )


@app.route('/admin_delete_skill/<int:skill_id>')
def admin_delete_skill(skill_id):

    if 'admin' not in session:
        return redirect(url_for('admin_login'))

    connection = get_db_connection()
    cursor = connection.cursor()

    # Delete student skill records first
    cursor.execute(
        "DELETE FROM student_skills WHERE skill_id = %s",
        (skill_id,)
    )

    # Delete career-skill relationships
    cursor.execute(
        "DELETE FROM career_skills WHERE skill_id = %s",
        (skill_id,)
    )

    # Delete the skill
    cursor.execute(
        "DELETE FROM skills WHERE skill_id = %s",
        (skill_id,)
    )

    connection.commit()

    cursor.close()
    connection.close()

    flash('Skill deleted successfully!')

    return redirect(url_for('admin_skills'))


@app.route('/admin_career_skills/<int:career_id>', methods=['GET', 'POST'])
def admin_career_skills(career_id):

    if 'admin' not in session:
        return redirect(url_for('admin_login'))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    # Get career
    cursor.execute(
        """
        SELECT career_id, career_name
        FROM careers
        WHERE career_id = %s
        """,
        (career_id,)
    )

    career = cursor.fetchone()

    if not career:
        cursor.close()
        connection.close()
        return "Career not found"

    # Save selected skills
    if request.method == 'POST':

        selected_skills = request.form.getlist('skills')

        # Remove existing skill relationships
        cursor.execute(
            """
            DELETE FROM career_skills
            WHERE career_id = %s
            """,
            (career_id,)
        )

        # Add selected skills
        for skill_id in selected_skills:

            cursor.execute(
                """
                INSERT INTO career_skills (career_id, skill_id)
                VALUES (%s, %s)
                """,
                (career_id, skill_id)
            )

        connection.commit()

        flash('Career skills updated successfully!')

    # Get all skills
    cursor.execute(
        """
        SELECT skill_id, skill_name
        FROM skills
        ORDER BY skill_name
        """
    )

    skills = cursor.fetchall()

    # Get currently selected skills
    cursor.execute(
        """
        SELECT skill_id
        FROM career_skills
        WHERE career_id = %s
        """,
        (career_id,)
    )

    selected = cursor.fetchall()

    selected_skill_ids = [
        skill['skill_id'] for skill in selected
    ]

        # Get assigned skill names
    cursor.execute(
        """
        SELECT s.skill_name
        FROM career_skills cs
        JOIN skills s
            ON cs.skill_id = s.skill_id
        WHERE cs.career_id = %s
        ORDER BY s.skill_name
        """,
        (career_id,)
    )

    assigned_skills = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
    'admin_career_skills.html',
    career=career,
    skills=skills,
    selected_skill_ids=selected_skill_ids,
    assigned_skills=assigned_skills
)     

@app.route('/admin_logout')
def admin_logout():

    session.pop('admin', None)

    return redirect(url_for('admin_login'))

@app.route('/student_dashboard')
def student_dashboard():

    if 'user' not in session:
        return redirect(url_for('login'))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    skill_details = []

    # Get student's career
    query = """
    SELECT users.name, careers.career_id, careers.career_name
    FROM users
    LEFT JOIN careers
    ON users.career_id = careers.career_id
    WHERE users.email = %s  
    """

    cursor.execute(query, (session['user'],))
    career = cursor.fetchone()

    total_skills = 0
    completed_skills = 0
    progress = 0

    if career:

        # Count required skills for the selected career
        query = """
        SELECT COUNT(*) AS total
        FROM career_skills
        WHERE career_id = %s
        """

        cursor.execute(query, (career['career_id'],))
        result = cursor.fetchone()

        total_skills = result['total']

        # Count skills selected by the student
        query = """
        SELECT COUNT(*) AS completed
        FROM student_skills
        WHERE user_id = (
            SELECT id FROM users WHERE email = %s
        )
        AND skill_id IN (
            SELECT skill_id
            FROM career_skills
            WHERE career_id = %s
        )
        """

        cursor.execute(
            query,
            (session['user'], career['career_id'])
        )

        result = cursor.fetchone()

        completed_skills = result['completed']

        # Calculate progress
        if total_skills > 0:
            progress = round(
                (completed_skills / total_skills) * 100
            )

            skill_details = []

            if career:

                query = """
                        SELECT 
                s.skill_name,
                CASE
                    WHEN ss.skill_id IS NOT NULL THEN 'Completed'
                    ELSE 'Missing'
                END AS status
            FROM career_skills cs
            JOIN skills s
                ON cs.skill_id = s.skill_id
            LEFT JOIN student_skills ss
                ON cs.skill_id = ss.skill_id
                AND ss.user_id = (
                    SELECT id
                    FROM users
                    WHERE email = %s
                )
            WHERE cs.career_id = %s
            """

            cursor.execute(
                query,
                (session['user'], career['career_id'])
            )

            skill_details = cursor.fetchall()

        cursor.close()
        connection.close()

    return render_template(
    'student_dashboard.html',
    name=career['name'] if career else '',
    career=career,
    total_skills=total_skills,
    completed_skills=completed_skills,
    progress=progress,
    skill_details=skill_details
)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))



@app.route("/careers")
def careers():
    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT career_id, career_name, career_description
            FROM careers
        """)
        career_rows = cursor.fetchall()

        careers = []

        for career in career_rows:
            career_id = career[0]

            cursor.execute("""
                SELECT s.skill_name
                FROM career_skills cs
                JOIN skills s ON cs.skill_id = s.skill_id
                WHERE cs.career_id = %s
                ORDER BY s.skill_name
            """, (career_id,))

            skill_rows = cursor.fetchall()
            required_skills = [row[0] for row in skill_rows]

            careers.append((
                career_id,
                career[1],
                career[2],
                required_skills
            ))

    finally:
        cursor.close()
        connection.close()

    return render_template("careers.html", careers=careers)

@app.route("/add-career", methods=["GET", "POST"])
def add_career():

    if 'admin' not in session:
        return redirect(url_for("admin_login"))

    if request.method == "POST":

        career_name = request.form["career_name"]
        description = request.form["description"]

        connection = get_db_connection()
        cursor = connection.cursor()

        query = """
        INSERT INTO careers
        (career_name, career_description)
        VALUES (%s, %s)
        """

        cursor.execute(
            query,
            (career_name, description)
        )

        connection.commit()

        cursor.close()
        connection.close()

        flash("Career added successfully!", "success")

        return redirect(url_for("admin_careers"))

    return render_template("add_career.html")

@app.route("/edit-career/<int:career_id>", methods=["GET", "POST"])
def edit_career(career_id):

    if not admin_required():
        flash("Admin access required.", "error")
        return redirect(url_for("admin_login"))

    connection = get_db_connection()
    cursor = connection.cursor()
    if request.method == "POST":

        career_name = request.form["career_name"]
        description = request.form["description"]
        required_skills = request.form["required_skills"]

        query = """
        UPDATE careers
        SET career_name = %s,
            career_description = %s,
            required_skills = %s
        WHERE career_id = %s
        """

        cursor.execute(
            query,
            (career_name, description, required_skills, career_id)
        )

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("careers"))

    cursor.execute(
        "SELECT * FROM careers WHERE career_id = %s",
        (career_id,)
    )

    career = cursor.fetchone()

    cursor.close()
    connection.close()

    return render_template("edit_career.html", career=career)


@app.route("/delete-career/<int:career_id>", methods=["POST"])
def delete_career(career_id):

    # Only authenticated admins can delete careers
    if not admin_required():
        flash("Admin access required.", "error")
        return redirect(url_for("admin_login"))

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        query = "DELETE FROM careers WHERE career_id = %s"
        cursor.execute(query, (career_id,))
        connection.commit()

        if cursor.rowcount > 0:
            flash("Career deleted successfully.", "success")
        else:
            flash("Career not found.", "error")

    except Exception:
        connection.rollback()
        flash(
            "Unable to delete this career. It may be linked to students or skills.",
            "error"
        )

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for("admin_careers"))

@app.route('/skills')
def skills():

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM skills")
    skills = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template('skills.html', skills=skills)

@app.route('/add-skill', methods=['GET', 'POST'])
def add_skill():

    if request.method == 'POST':

        skill_name = request.form["skill_name"]
        description = request.form["description"]

        connection = get_db_connection()
        cursor = connection.cursor()

        query = """
        INSERT INTO skills (skill_name, description)
        VALUES (%s, %s)
        """

        cursor.execute(query, (skill_name, description))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("skills"))

    return render_template("add_skill.html")

@app.route('/edit-skill/<int:skill_id>', methods=['GET', 'POST'])
def edit_skill(skill_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    if request.method == 'POST':

        skill_name = request.form["skill_name"]
        description = request.form["description"]

        query = """
        UPDATE skills
        SET skill_name = %s,
            description = %s
        WHERE skill_id = %s
        """

        cursor.execute(
            query,
            (skill_name, description, skill_id)
        )

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("skills"))

    cursor.execute(
        "SELECT * FROM skills WHERE skill_id = %s",
        (skill_id,)
    )

    skill = cursor.fetchone()

    cursor.close()
    connection.close()

    return render_template(
        "edit_skill.html",
        skill=skill
    )

@app.route('/delete-skill/<int:skill_id>')
def delete_skill(skill_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = "DELETE FROM skills WHERE skill_id = %s"

    cursor.execute(query, (skill_id,))

    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for("skills"))

@app.route('/select-skills', methods=['GET', 'POST'])
def select_skills():

    if 'user' not in session:
        return redirect(url_for('login'))

    connection = get_db_connection()
    cursor = connection.cursor()

    # Get logged-in user's ID
    cursor.execute(
        "SELECT id FROM users WHERE email = %s",
        (session['user'],)
    )

    user = cursor.fetchone()
    user_id = user[0]

    if request.method == 'POST':

        selected_skills = request.form.getlist('skills')

        # Remove old skills
        cursor.execute(
            "DELETE FROM student_skills WHERE user_id = %s",
            (user_id,)
        )

        # Save selected skills and levels
        for skill_id in selected_skills:

            level = request.form.get(
                f"level_{skill_id}",
                "Beginner"
            )

            cursor.execute(
                """
                INSERT INTO student_skills
                (user_id, skill_id, skill_level)
                VALUES (%s, %s, %s)
                """,
                (user_id, skill_id, level)
            )

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for('student_dashboard'))

    # Get all skills
    cursor.execute("SELECT * FROM skills")
    skills = cursor.fetchall()

    # Get student's existing skills and levels
    cursor.execute(
        """
        SELECT skill_id, skill_level
        FROM student_skills
        WHERE user_id = %s
        """,
        (user_id,)
    )

    rows = cursor.fetchall()

    selected_skills = [row[0] for row in rows]

    selected_levels = {
        row[0]: row[1]
        for row in rows
    }

    cursor.close()
    connection.close()

    return render_template(
        'select_skills.html',
        skills=skills,
        selected_skills=selected_skills,
        selected_levels=selected_levels
    )



@app.route('/skill-gap')
def skill_gap():

    if 'user' not in session:
        return redirect(url_for('login'))

    connection = get_db_connection()
    cursor = connection.cursor()

    # Get logged-in user's career
    cursor.execute(
        """
        SELECT career_id
        FROM users
        WHERE email = %s
        """,
        (session['user'],)
    )

    user = cursor.fetchone()

    if not user or user[0] is None:
        cursor.close()
        connection.close()
        flash("Please select a career first.", "error")
        return redirect(url_for('careers'))

    career_id = user[0]

    # Get career details
    cursor.execute(
        """
        SELECT career_name
        FROM careers
        WHERE career_id = %s
        """,
        (career_id,)
    )

    career = cursor.fetchone()

    if not career:
        cursor.close()
        connection.close()
        flash(
            "Selected career was not found. Please select a career again.",
            "error"
        )
        return redirect(url_for('careers'))

    # Get student's selected skills
    cursor.execute(
        """
        SELECT skills.skill_name, student_skills.skill_level
        FROM student_skills
        JOIN skills
            ON student_skills.skill_id = skills.skill_id
        JOIN users
            ON student_skills.user_id = users.id
        WHERE users.email = %s
        """,
        (session['user'],)
    )

    student_skills = cursor.fetchall()

    # Get required skills from the career_skills mapping table
    cursor.execute(
        """
        SELECT s.skill_name
        FROM career_skills cs
        JOIN skills s
            ON cs.skill_id = s.skill_id
        WHERE cs.career_id = %s
        ORDER BY s.skill_name
        """,
        (career_id,)
    )

    required_skills = [
        row[0].strip()
        for row in cursor.fetchall()
        if row[0]
    ]

    # Close database connection after all queries
    cursor.close()
    connection.close()

    # Convert student's skills into a lowercase set
    student_skill_names = {
        skill[0].strip().lower()
        for skill in student_skills
        if skill[0]
    }

    # Find matched and missing skills
    matched_skills = []
    missing_skills = []

    for skill in required_skills:
        if skill.lower() in student_skill_names:
            matched_skills.append(skill)
        else:
            missing_skills.append(skill)

    # Calculate skill score
    if required_skills:
        skill_score = round(
            (len(matched_skills) / len(required_skills)) * 100
        )
    else:
        skill_score = 0

    # AI Skill Gap Analysis using Gemini
    ai_analysis = ""

    # Show a success message when all required skills are matched
    if required_skills and not missing_skills:

        ai_analysis = """
Congratulations! You have all the required skills
for your selected career.

Your skill match is 100%. Keep practising your skills,
build real-world projects, and continue learning to
strengthen your career readiness.
"""

    elif missing_skills:

        prompt = f"""
You are an AI career guidance assistant.

The student's career goal is: {career[0]}

Required skills for this career:
{", ".join(required_skills)}

Student's current skills and levels:
{", ".join([
    str(skill[0]) + " (" + str(skill[1] or "Not specified") + ")"
    for skill in student_skills
])}

Missing skills:
{", ".join(missing_skills)}

Analyze the student's skill gap and provide the response
in exactly this format:

MISSING SKILLS:
For each missing skill, write:
- Skill: [skill name]
- Priority: [High/Medium/Low]
- Why Important: [short explanation]

LEARNING RECOMMENDATIONS:
Give a short learning recommendation for each missing skill.

OVERALL RECOMMENDATION:
Give a short personalized recommendation for the student.

Keep the response simple, clear, and suitable for a BCA student.
Do not include skills that the student already has.
"""

        # Backup analysis if Gemini is unavailable
        def generate_fallback_analysis():

            if not missing_skills:
                return (
                    "Excellent! You have achieved a 100% skill match "
                    "for your selected career. You have all the required "
                    "skills listed in the system. Keep practising these "
                    "skills and build projects to strengthen your "
                    "practical knowledge."
                )

            missing_text = ", ".join(missing_skills)

            matched_text = (
                ", ".join(matched_skills)
                if matched_skills
                else "No required skills matched yet"
            )

            return f"""
LOCAL SKILL GAP ANALYSIS

Your skill analysis has been generated successfully.

Career: {career[0]}
Skill Match: {skill_score}%

Completed Skills:
{matched_text}

Missing Skills:
{missing_text}

LEARNING RECOMMENDATIONS

1. Start learning the missing skills listed above.
2. Practise each skill using hands-on exercises.
3. Build a small project related to your selected career.
4. Update your skills as you gain knowledge and experience.

CAREER RECOMMENDATION

You should focus on improving your missing skills to
increase your readiness for the {career[0]} career.

Note: Gemini AI is currently unavailable. This analysis
was generated using the system's local skill-gap data.
"""

        
        # Retry Gemini for temporary API failures
        ai_analysis = ""

        for attempt in range(3):
            try:
                response = client.models.generate_content(
                    model="gemini-3.6-flash",
                    contents=prompt
                )

                if response.text and response.text.strip():
                    ai_analysis = response.text.strip()
                    break

                print("Gemini returned an empty response.")

            except Exception as e:
                print(f"Gemini attempt {attempt + 1} failed: {e}")

            if attempt < 2:
                time.sleep(2 * (attempt + 1))

        # Use local analysis only if all attempts fail
        if not ai_analysis:
            ai_analysis = generate_fallback_analysis()


    return render_template(
        'skill_gap.html',
        career_name=career[0],
        required_skills=required_skills,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        skill_score=skill_score,
        ai_analysis=ai_analysis
    )



@app.route("/recommendation")
def recommendation():

    if "user" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        # Get user ID and selected career ID
        cursor.execute(
            "SELECT id, career_id FROM users WHERE email = %s",
            (session["user"],)
        )

        user = cursor.fetchone()

        if not user:
            flash("User not found. Please log in again.")
            return redirect(url_for("login"))

        user_id = user[0]
        selected_career_id = user[1]

        if not selected_career_id:
            flash("Please select a career from your dashboard first.")
            return redirect(url_for("student_dashboard"))

        # Get the selected career name
        cursor.execute(
            "SELECT career_name FROM careers WHERE career_id = %s",
            (selected_career_id,)
        )

        career_row = cursor.fetchone()

        if not career_row:
            flash("Selected career was not found.")
            return redirect(url_for("student_dashboard"))

        selected_career = career_row[0]

        # Get student's selected skills
        cursor.execute("""
            SELECT s.skill_name
            FROM student_skills ss
            JOIN skills s ON ss.skill_id = s.skill_id
            WHERE ss.user_id = %s
        """, (user_id,))

        selected_skills = [
            row[0] for row in cursor.fetchall()
        ]

    finally:
        cursor.close()
        connection.close()

    # Prepare input for the trained ML model
    import pandas as pd

    feature_names = list(model.feature_names_in_)

    selected_skill_names = {
        skill.strip().casefold()
        for skill in selected_skills
    }

    student_input = pd.DataFrame(
        [[
            int(feature.strip().casefold() in selected_skill_names)
            for feature in feature_names
        ]],
        columns=feature_names
    )

        # Predict an alternative career using ML
    prediction = model.predict(student_input)[0]

    # If the predicted career is the selected career,
    # choose the next-best alternative from the model
    if prediction == selected_career:
        probabilities = model.predict_proba(student_input)[0]
        classes = model.classes_

        ranked_careers = sorted(
            zip(classes, probabilities),
            key=lambda item: item[1],
            reverse=True
        )

        recommended_career = next(
            (
                career_name
                for career_name, probability in ranked_careers
                if career_name != selected_career
            ),
            None
        )
    else:
        recommended_career = prediction
    # Required skills for all 15 careers
    career_skills = {

        "Data Analyst": [
            "Excel", "SQL", "Python", "Pandas",
            "Data Visualization", "Statistics", "Data Cleaning"
        ],

        "Web Developer": [
            "HTML", "CSS", "JavaScript", "Git", "React"
        ],

        "AI/ML Engineer": [
            "Python", "SQL", "Machine Learning",
            "Statistics", "Deep Learning", "Pandas"
        ],

        "Java Developer": [
            "Java", "SQL", "Git", "Linux"
        ],

        "Python Developer": [
            "Python", "Flask", "SQL", "Git", "Linux"
        ],

        "Full Stack Developer": [
            "HTML", "CSS", "JavaScript", "React",
            "Python", "Flask", "SQL", "Git"
        ],

        "Data Scientist": [
            "Python", "SQL", "Pandas", "Statistics",
            "Data Cleaning", "Machine Learning",
            "Data Visualization"
        ],

        "Generative AI Engineer": [
            "Python", "Generative AI", "Prompt Engineering",
            "Flask", "Machine Learning"
        ],

        "Cybersecurity Analyst": [
            "Cybersecurity", "Computer Networks",
            "Linux", "Python"
        ],

        "Cloud Engineer": [
            "AWS", "Linux", "Docker",
            "Computer Networks", "Git"
        ],

        "DevOps Engineer": [
            "Linux", "Docker", "CI/CD", "AWS", "Git"
        ],

        "Database Administrator": [
            "SQL", "Python", "Linux", "Computer Networks"
        ],

        "Business Analyst": [
            "Excel","SQL", "Power BI",
            "Data Visualization","Data Cleaning"
        ],

        "Power BI Developer": [
            "Power BI", "Excel", "Advanced Excel", "SQL",
            "Data Visualization", "Data Cleaning",
            "Business Analytics"
        ],

        "UI/UX Designer": [
            "Figma", "HTML", "CSS", "JavaScript",
            "UI Design", "UX Research",
            "Wireframing", "Prototyping"
        ]
    }

    # Learning roadmaps for all 15 careers
    career_paths = {

        "Data Analyst": [
            "Learn Excel and spreadsheet analysis",
            "Learn SQL and database queries",
            "Learn Python and Pandas",
            "Practice data cleaning and visualization",
            "Build data analysis projects",
            "Apply for internships and jobs"
        ],

        "Web Developer": [
            "Learn HTML and CSS",
            "Learn JavaScript",
            "Learn Git and GitHub",
            "Learn React",
            "Build responsive websites",
            "Apply for internships and jobs"
        ],

        "AI/ML Engineer": [
            "Learn Python programming",
            "Learn SQL and Pandas",
            "Study statistics fundamentals",
            "Learn machine learning algorithms",
            "Explore deep learning",
            "Build AI and ML projects"
        ],

        "Java Developer": [
            "Learn Core Java",
            "Understand object-oriented programming",
            "Learn SQL and databases",
            "Practice Git and Linux basics",
            "Build Java applications",
            "Apply for internships and jobs"
        ],

        "Python Developer": [
            "Learn Python fundamentals",
            "Practice Python programming",
            "Learn Flask and backend development",
            "Learn SQL and databases",
            "Build Python applications",
            "Apply for internships and jobs"
        ],

        "Full Stack Developer": [
            "Learn HTML, CSS and JavaScript",
            "Learn React for frontend development",
            "Learn Python and Flask",
            "Learn SQL and databases",
            "Connect frontend and backend",
            "Build full-stack projects"
        ],

        "Data Scientist": [
            "Learn Python and SQL",
            "Practice Pandas and data cleaning",
            "Learn statistics fundamentals",
            "Study machine learning",
            "Practice data visualization",
            "Build data science projects"
        ],

        "Generative AI Engineer": [
            "Learn Python programming",
            "Understand machine learning fundamentals",
            "Learn generative AI concepts",
            "Practice prompt engineering",
            "Build AI applications using Flask",
            "Develop and test AI projects"
        ],

        "Cybersecurity Analyst": [
            "Learn computer networks",
            "Understand Linux fundamentals",
            "Study cybersecurity concepts",
            "Practice Python scripting",
            "Learn security monitoring fundamentals",
            "Build practical security lab projects"
        ],

        "Cloud Engineer": [
            "Learn Linux fundamentals",
            "Understand computer networking",
            "Learn AWS cloud services",
            "Practice Git and Docker",
            "Deploy applications to the cloud",
            "Build cloud projects"
        ],

        "DevOps Engineer": [
            "Learn Linux and Git",
            "Understand software development workflows",
            "Learn Docker",
            "Study CI/CD pipelines",
            "Explore AWS cloud services",
            "Automate a project deployment"
        ],

        "Database Administrator": [
            "Learn SQL and database fundamentals",
            "Practice database design",
            "Learn database backup and recovery",
            "Understand Linux basics",
            "Study database security",
            "Build and manage a sample database"
        ],

        "Business Analyst": [
            "Learn Excel and Advanced Excel",
            "Understand business processes",
            "Practice SQL and data analysis",
            "Learn Power BI and data visualization",
            "Practice requirements analysis and communication",
            "Build a business analysis case study"
        ],

        "Power BI Developer": [
            "Learn Excel and Advanced Excel",
            "Learn SQL fundamentals",
            "Study Power BI",
            "Practice data cleaning and visualization",
            "Create interactive dashboards",
            "Build a business reporting project"
        ],

        "UI/UX Designer": [
            "Learn UI and UX design fundamentals",
            "Learn Figma",
            "Practice UX research",
            "Create wireframes and prototypes",
            "Design responsive interface layouts",
            "Build a UI/UX portfolio"
        ]
    }

    # Use the student's selected career for the main roadmap
    required_skills = career_skills.get(selected_career, [])
    career_path = career_paths.get(selected_career, [])
    

    # Find missing skills for the selected career
    selected_skill_lookup = {
        skill.strip().casefold()
        for skill in selected_skills
    }

    missing_skills = [
        skill for skill in required_skills
        if skill.strip().casefold() not in selected_skill_lookup
    ]

    # Send both careers separately to the template
    return render_template(
        "recommendation.html",
        career=selected_career,
        recommended_career=recommended_career,
        selected_skills=selected_skills,
        required_skills=required_skills,
        missing_skills=missing_skills,
        career_path=career_path
        )


@app.route("/jobs")
def jobs():
    if "user" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT career_id FROM users WHERE email = %s",
            (session["user"],)
        )
        user = cursor.fetchone()

        if not user or not user[0]:
            flash("Please select a career before viewing job opportunities.")
            return redirect(url_for("student_dashboard"))

        cursor.execute(
            "SELECT career_name FROM careers WHERE career_id = %s",
            (user[0],)
        )
        career_row = cursor.fetchone()

        if not career_row:
            flash("Your selected career was not found.")
            return redirect(url_for("student_dashboard"))

        selected_career = career_row[0]

    finally:
        cursor.close()
        connection.close()

    job_listings = fetch_jobs(selected_career)

    return render_template(
        "jobs.html",
        career=selected_career,
        jobs=job_listings or [],
        api_error=job_listings is None
    )

    
    

@app.route('/progress')
def progress():

    if 'user' not in session:
        return redirect(url_for('login'))

    user_email = session['user']

    db = get_db_connection()
    cursor = db.cursor(dictionary=True, buffered=True)

    try:
        # Get user ID and selected career
        cursor.execute("""
            SELECT id, career_id
            FROM users
            WHERE email = %s
        """, (user_email,))

        user = cursor.fetchone()

        if not user or not user['career_id']:
            return render_template(
                'progress.html',
                completed=0,
                required=0,
                percentage=0,
                achievements=[],
                total_skills=0,
                skills=[]
            )

        user_id = user['id']
        career_id = user['career_id']

        # Get selected career name
        cursor.execute("""
        SELECT career_name
        FROM careers
        WHERE career_id = %s
        """, (career_id,))

        career = cursor.fetchone()
        selected_career = career['career_name'] if career else "Unknown Career"

        # Get required skills for the selected career
        cursor.execute("""
            SELECT skill_id
            FROM career_skills
            WHERE career_id = %s
        """, (career_id,))

        required_skills = cursor.fetchall()

        # Get student's selected skills
        cursor.execute("""
            SELECT skill_id
            FROM student_skills
            WHERE user_id = %s
        """, (user_id,))

        user_skills = cursor.fetchall()

        # Get skill names and proficiency levels
        cursor.execute("""
            SELECT s.skill_name, ss.skill_level
            FROM student_skills ss
            JOIN skills s ON ss.skill_id = s.skill_id
            WHERE ss.user_id = %s
        """, (user_id,))

        skills = cursor.fetchall()

        required = len(required_skills)

        user_skill_ids = {
            skill['skill_id']
            for skill in user_skills
        }

        completed = sum(
            1 for skill in required_skills
            if skill['skill_id'] in user_skill_ids
        )

        percentage = int(
            (completed / required) * 100
        ) if required > 0 else 0

        
        print("Completed skills:", completed)
        print("Required skills:", required)

        # Remove Career Ready if current progress is below 75%
        if percentage < 75:
            cursor.execute("""
        DELETE FROM achievements
        WHERE user_id = %s
        AND badge_name = %s
    """, (user_id, 'Career Ready'))

        # Award achievements based on current progress
        badges_to_award = []


        if len(user_skills) >= 3:
            badges_to_award.append((
                'Skill Explorer',
                'Selected at least 3 skills'
            ))

        if percentage >= 75:
            badges_to_award.append((
                'Career Ready',
                'Completed 75% or more of required skills'
            ))

        if required > 0 and percentage == 100:
            badges_to_award.append((
                'Skill Master',
                'Completed all required skills'
            ))

        for badge_name, badge_description in badges_to_award:

            cursor.execute("""
                SELECT id
                FROM achievements
                WHERE user_id = %s
                AND badge_name = %s
                LIMIT 1
            """, (user_id, badge_name))

            if not cursor.fetchone():
                cursor.execute("""
                    INSERT INTO achievements
                    (user_id, badge_name, badge_description)
                    VALUES (%s, %s, %s)
                """, (
                    user_id,
                    badge_name,
                    badge_description
                ))

        db.commit()

        # Get all earned achievements
        cursor.execute("""
            SELECT badge_name, badge_description, earned_date
            FROM achievements
            WHERE user_id = %s
            ORDER BY earned_date DESC
        """, (user_id,))

        achievements = cursor.fetchall()

        return render_template(
            'progress.html',
            selected_career=selected_career,
            completed=completed,
            required=required,
            percentage=percentage,
            achievements=achievements,
            total_skills=len(user_skills),
            skills=skills
        )

    finally:
        cursor.close()
        db.close()


# ---------------- AI MOCK INTERVIEW HELPERS ----------------

def load_interview_questions():
    """Load fallback interview questions from the JSON file."""
    file_path = os.path.join(
        app.root_path, "data", "interview_questions.json"
    )

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def generate_interview_questions(career_name, number_of_questions=5):
    """Generate career-specific questions using Gemini."""
    try:
        prompt = f"""
        Generate exactly {number_of_questions} open-ended mock interview
        questions for a beginner preparing for a {career_name} job.

        Return ONLY a valid JSON array of strings.
        Do not include answers, numbering, or markdown.

        Example:
        ["What is SQL?", "Explain data cleaning."]
        """

        response = client.models.generate_content(
            model="gemini-3.6-flash",
            contents=prompt
        )

        response_text = response.text.strip()

        # Remove markdown code fences if Gemini adds them.
        if response_text.startswith("```"):
            response_text = response_text.split("\n", 1)[1]
            response_text = response_text.rsplit("```", 1)[0].strip()

        questions = json.loads(response_text)

        if isinstance(questions, list) and questions:
            questions = [
                question for question in questions
                if isinstance(question, str) and question.strip()
            ]
            if questions:
                return questions[:number_of_questions]

    except Exception as error:
        print("Gemini question generation failed:", error)

    # Fallback: use the local JSON question bank.
    try:
        question_bank = load_interview_questions()

        if career_name in question_bank:
            questions = question_bank[career_name]
        else:
            matching_key = next(
                (
                    key for key in question_bank
                    if key.strip().casefold()
                    == career_name.strip().casefold()
                ),
                None
            )
            questions = question_bank.get(matching_key, []) if matching_key else []

        return questions[:number_of_questions]

    except Exception as error:
        print("Could not load fallback questions:", error)
        return []


# ---------------- AI MOCK INTERVIEW ROUTE ----------------

@app.route("/interview")
def interview():

    if "user" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        # Get the student's selected career
        cursor.execute("""
            SELECT c.career_name
            FROM users u
            JOIN careers c ON u.career_id = c.career_id
            WHERE u.email = %s
        """, (session["user"],))

        career_row = cursor.fetchone()

        if not career_row:
            flash("Please select a career before starting an interview.")
            return redirect(url_for("student_dashboard"))

        career_name = career_row[0]

    finally:
        cursor.close()
        connection.close()

    # Generate five career-specific interview questions
    questions = generate_interview_questions(
        career_name,
        number_of_questions=5
    )

    if not questions:
        flash("Interview questions could not be loaded. Please try again.")
        return redirect(url_for("student_dashboard"))

    return render_template(
        "interview.html",
        career=career_name,
        questions=questions
    )



@app.route("/evaluate_interview", methods=["POST"])
def evaluate_interview():
    if "user" not in session:
        return redirect(url_for("login"))

    questions = request.form.getlist("questions[]")
    answers = request.form.getlist("answers[]")

    # Validate submitted answers
    if not questions or len(questions) != len(answers):
        flash("Invalid interview submission. Please try again.")
        return redirect(url_for("interview"))

    if len(questions) != 5:
        flash("Please submit all 5 interview answers.")
        return redirect(url_for("interview"))

    if any(not answer.strip() for answer in answers):
        flash("Please answer all 5 questions before submitting.")
        return redirect(url_for("interview"))

    # Get the student's selected career
    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT c.career_name
            FROM users u
            JOIN careers c ON u.career_id = c.career_id
            WHERE u.email = %s
        """, (session["user"],))

        career_row = cursor.fetchone()

    finally:
        cursor.close()
        connection.close()

    if not career_row:
        flash("Please select a career before starting an interview.")
        return redirect(url_for("student_dashboard"))

    career_name = career_row[0]

    interview_data = [
        {
            "question": question,
            "answer": answer.strip()
        }
        for question, answer in zip(questions, answers)
    ]

    evaluation = None
    evaluation_mode = "AI"

    # Try Gemini evaluation first
    prompt = f"""
    You are a professional interviewer evaluating a beginner
    applying for a {career_name} position.

    Evaluate each answer fairly based on correctness,
    relevance, clarity, and completeness.
    Do not expect advanced knowledge from a beginner.

    Interview responses:
    {json.dumps(interview_data, ensure_ascii=False)}

    Return ONLY valid JSON in this structure:
    {{
        "results": [
            {{
                "question": "Interview question",
                "answer": "Student answer",
                "score": 7,
                "feedback": "Specific feedback"
            }}
        ],
        "strengths": ["Strength 1"],
        "improvements": ["Improvement 1"],
        "overall_feedback": "Overall performance summary"
    }}

    Include exactly 5 results in the same order.
    Scores must be whole numbers from 0 to 10.
    """

    try:
        response = client.models.generate_content(
            model="gemini-3.6-flash",
            contents=prompt
        )

        if not response.text:
            raise ValueError("Gemini returned an empty response.")

        response_text = response.text.strip()

        if response_text.startswith("```"):
            response_text = response_text.split("\n", 1)[1]
            response_text = response_text.rsplit("```", 1)[0].strip()

        evaluation = json.loads(response_text)
        results = evaluation.get("results", [])

        if len(results) != 5:
            raise ValueError("Gemini did not return 5 results.")

        scores = []

        for item in results:
            score = int(item["score"])

            if not 0 <= score <= 10:
                raise ValueError("Invalid score returned by Gemini.")

            item["score"] = score
            scores.append(score)

            if not item.get("feedback"):
                item["feedback"] = "Review your answer for completeness."

        evaluation["results"] = results
        evaluation["total_score"] = sum(scores)
        evaluation["max_score"] = 50
        evaluation["percentage"] = round(sum(scores) / 50 * 100)

        evaluation.setdefault("strengths", [])
        evaluation.setdefault("improvements", [])
        evaluation.setdefault(
            "overall_feedback",
            "Review the individual feedback for each answer."
        )

    except Exception as error:
        print("Gemini evaluation unavailable:", error)

        # Fallback: assess answer completeness, not technical correctness
        evaluation_mode = "Basic"

        results = []
        scores = []

        for item in interview_data:
            answer = item["answer"]
            word_count = len(answer.split())

            # Simple completeness score out of 10
            if word_count >= 50:
                score = 10
            elif word_count >= 35:
                score = 8
            elif word_count >= 20:
                score = 6
            elif word_count >= 10:
                score = 4
            else:
                score = 2

            scores.append(score)

            results.append({
                "question": item["question"],
                "answer": answer,
                "score": score,
                "feedback": (
                    f"Your answer contains {word_count} words. "
                    "This basic score measures answer length only, "
                    "not technical correctness. Review the topic "
                    "and include relevant concepts and examples."
                )
            })

        evaluation = {
            "results": results,
            "total_score": sum(scores),
            "max_score": 50,
            "percentage": round(sum(scores) / 50 * 100),
            "strengths": [
                "You attempted all five interview questions."
            ],
            "improvements": [
                "Include accurate technical concepts and examples.",
                "Review each topic to verify your answers."
            ],
            "overall_feedback": (
                "Basic evaluation was used because AI evaluation "
                "was unavailable. The score reflects answer length "
                "only and does not measure technical correctness."
            )
        }

    return render_template(
        "interview_results.html",
        career=career_name,
        evaluation=evaluation,
        evaluation_mode=evaluation_mode
    )

    

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )

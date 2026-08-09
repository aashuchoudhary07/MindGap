from flask import Flask, render_template, request, redirect, session,jsonify
import sqlite3

app = Flask(__name__)

app.secret_key = "mindgap_secret_key"


def create_database():

    connection = sqlite3.connect("database.db")
    cursor = connection.cursor()


    # STUDENTS TABLE

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students
        (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)


    # SAMPLE STUDENT

    cursor.execute("""
        INSERT OR IGNORE INTO students
        (id, name, email, password)
        VALUES
        (1, 'Aashu', 'aashu@gmail.com', '1234')
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS teachers
    (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
""")

    cursor.execute("""
    INSERT OR IGNORE INTO teachers
    (id, name, email, password)
    VALUES
    (1, 'MindGap Teacher', 'teacher@mindgap.com', '1234')
""")
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS subjects
    (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL
    )
""")

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS topics
    (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        subject_id INTEGER NOT NULL,
        name TEXT NOT NULL,
        FOREIGN KEY(subject_id)
        REFERENCES subjects(id)
    )
""")

    # QUESTIONS TABLE

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS questions
        (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            option_a TEXT NOT NULL,
            option_b TEXT NOT NULL,
            option_c TEXT NOT NULL,
            option_d TEXT NOT NULL,
            correct_answer TEXT NOT NULL,
            concept TEXT NOT NULL
        )
                   
    """)
    try:

        cursor.execute("""
        ALTER TABLE questions
        ADD COLUMN difficulty TEXT DEFAULT 'Medium'
    """)

    except sqlite3.OperationalError:

      pass


    


    # RESPONSES TABLE

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS responses
        (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            question_id INTEGER,
            selected_answer TEXT,
            is_correct INTEGER,
            time_taken REAL,
            answer_changes INTEGER
        )
    """)


    # ATTEMPTS TABLE

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attempts
        (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)


    # CHECK ATTEMPT_ID COLUMN

    cursor.execute("PRAGMA table_info(responses)")

    columns = cursor.fetchall()

    column_names = [
        column[1]
        for column in columns
    ]
    


    # ADD ATTEMPT_ID IF NOT EXISTS

    if "attempt_id" not in column_names:

        cursor.execute("""
            ALTER TABLE responses
            ADD COLUMN attempt_id INTEGER
        """)
    cursor.execute("PRAGMA table_info(questions)")

    question_columns = cursor.fetchall()

    question_column_names = [
    column[1]
    for column in question_columns
]

    if "topic_id" not in question_column_names:

     cursor.execute("""
        ALTER TABLE questions
        ADD COLUMN topic_id INTEGER
    """)    


    # SAMPLE QUESTIONS

    questions = [

        (
            1,
            "How many times will the loop execute? for(int i=0; i<5; i++)",
            "4",
            "5",
            "6",
            "Infinite",
            "B",
            "Loop Termination"
        ),

        (
            2,
            "What is the first valid index of an array in Java?",
            "1",
            "-1",
            "0",
            "Depends on array",
            "C",
            "Array Indexing"
        ),

        (
            3,
            "What happens if recursion has no base case?",
            "Program stops normally",
            "Infinite recursive calls",
            "Compile error",
            "Nothing",
            "B",
            "Recursion Base Case"
        ),

        (
            4,
            "What does i++ do?",
            "Decreases i by 1",
            "Increases i by 2",
            "Increases i by 1",
            "Resets i",
            "C",
            "Increment Operator"
        ),

        (
            5,
            "Which condition terminates this loop? while(x < 10)",
            "x < 10",
            "x > 10",
            "x >= 10",
            "x == 0",
            "C",
            "Loop Termination"
        )
    ]


    cursor.executemany("""
        INSERT OR IGNORE INTO questions
        (
            id,
            question,
            option_a,
            option_b,
            option_c,
            option_d,
            correct_answer,
            concept
            
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, questions)


    connection.commit()
    connection.close()

def analyze_responses(responses):

    concept_data = {}

    total_correct = 0

    for response in responses:

        concept = response[0]
        is_correct = response[1]
        time_taken = response[2]
        answer_changes = response[3]

        if concept not in concept_data:

            concept_data[concept] = {
                "score": 0,
                "questions": 0
            }

        confusion_score = 0

        if is_correct == 0:
            confusion_score += 40
        else:
            total_correct += 1

        if time_taken > 20:
            confusion_score += 20

        if answer_changes > 0:
            confusion_score += 15

        concept_data[concept]["score"] += confusion_score

        concept_data[concept]["questions"] += 1


    analysis = []

    strong_concepts = 0
    concept_gaps = 0


    for concept, data in concept_data.items():

        average_score = (
            data["score"] / data["questions"]
        )

        if average_score <= 30:

            level = "Low"
            strong_concepts += 1

        elif average_score <= 60:

            level = "Medium"

        else:

            level = "High"
            concept_gaps += 1


        analysis.append({

            "concept": concept,

            "score": round(average_score),

            "level": level

        })


    understanding_score = 0

    if len(responses) > 0:

        understanding_score = round(
            (total_correct / len(responses)) * 100
        )


    analysis.sort(
        key=lambda item: item["score"],
        reverse=True
    )


    return {
        "understanding_score": understanding_score,
        "strong_concepts": strong_concepts,
        "concept_gaps": concept_gaps,
        "analysis": analysis
    }

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/login", methods=["POST"])
def login():

    email = request.form["email"]
    password = request.form["password"]

    connection = sqlite3.connect("database.db")

    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM students WHERE email=? AND password=?",
        (email, password)
    )

    student = cursor.fetchone()

    connection.close()

    if student:

        session["student_id"] = student[0]
        session["student_name"] = student[1]

        return redirect("/dashboard")

    return "Invalid Email or Password"

@app.route("/teacher-login", methods=["GET", "POST"])
def teacher_login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        connection = sqlite3.connect("database.db")
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM teachers
            WHERE email = ?
            AND password = ?
        """, (email, password))

        teacher = cursor.fetchone()

        connection.close()

        if teacher:

            session["teacher_id"] = teacher[0]
            session["teacher_name"] = teacher[1]

            return redirect("/teacher-dashboard")

        return render_template(
            "teacher_login.html",
            error="Invalid teacher credentials"
        )

    return render_template("teacher_login.html")


@app.route("/dashboard")
def dashboard():

    if "student_id" not in session:
        return redirect("/")

    student_id = session["student_id"]

    connection = sqlite3.connect("database.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id
        FROM attempts
        WHERE student_id = ?
        ORDER BY id DESC
    """, (student_id,))

    attempt_rows = cursor.fetchall()

    if len(attempt_rows) == 0:
        connection.close()

        return render_template(
            "dashboard.html",
            name=session["student_name"],
            understanding_score=None,
            strong_concepts=0,
            concept_gaps=0,
            analysis=[],
            improvement_data=[],
            main_gap=None,
            slight_hesitation=None
        )

    concept_latest = {}
    attempt_results = {}

    # Attempts latest-to-oldest hain, isliye har concept ka first result latest hoga.
    for attempt in attempt_rows:

        attempt_id = attempt[0]

        cursor.execute("""
            SELECT
                questions.concept,
                responses.is_correct,
                responses.time_taken,
                responses.answer_changes
            FROM responses
            JOIN questions
            ON responses.question_id = questions.id
            WHERE responses.student_id = ?
            AND responses.attempt_id = ?
        """, (student_id, attempt_id))

        responses = cursor.fetchall()

        if len(responses) == 0:
            continue

        result = analyze_responses(responses)
        attempt_results[attempt_id] = result

        for item in result["analysis"]:
            concept = item["concept"]

            if concept not in concept_latest:
                concept_latest[concept] = item

    analysis = list(concept_latest.values())
    analysis.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    strong_concepts = 0
    concept_gaps = 0

    for item in analysis:

        if item["score"] <= 30:
            strong_concepts += 1

        elif item["score"] > 60:
            concept_gaps += 1

    if len(analysis) > 0:

        total_confusion = sum(
            item["score"]
            for item in analysis
        )

        average_confusion = (
            total_confusion / len(analysis)
        )

        understanding_score = round(
            100 - average_confusion
        )

    else:
        understanding_score = None

    improvement_data = []

    # Same concept ki latest aur previous attempt compare karo.
    concept_attempt_scores = {}

    for attempt in attempt_rows:

        attempt_id = attempt[0]

        if attempt_id not in attempt_results:
            continue

        for item in attempt_results[attempt_id]["analysis"]:

            concept = item["concept"]

            if concept not in concept_attempt_scores:
                concept_attempt_scores[concept] = []

            concept_attempt_scores[concept].append(
                item["score"]
            )

    for concept, scores in concept_attempt_scores.items():

        if len(scores) < 2:
            continue

        current_score = scores[0]
        previous_score = scores[1]
        difference = previous_score - current_score

        if difference > 0:
            status = "Improved"

        elif difference < 0:
            status = "Needs Attention"

        else:
            status = "No Change"

        improvement_data.append({
            "concept": concept,
            "previous_score": previous_score,
            "current_score": current_score,
            "difference": abs(difference),
            "status": status
        })

    main_gap = None
    slight_hesitation = None

    if len(analysis) > 0:

        highest_confusion = max(
            analysis,
            key=lambda item: item["score"]
        )

        if highest_confusion["score"] > 30:
            main_gap = highest_confusion

        elif highest_confusion["score"] > 0:
            slight_hesitation = highest_confusion

    connection.close()

    return render_template(
        "dashboard.html",
        name=session["student_name"],
        understanding_score=understanding_score,
        strong_concepts=strong_concepts,
        concept_gaps=concept_gaps,
        analysis=analysis,
        improvement_data=improvement_data,
        main_gap=main_gap,
        slight_hesitation=slight_hesitation
    )


@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")

@app.route("/quiz/<int:topic_id>")
def quiz(topic_id):

    if "student_id" not in session:
        return redirect("/")

    student_id = session["student_id"]

    connection = sqlite3.connect("database.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            topics.id,
            topics.name,
            subjects.name,
            subjects.id
        FROM topics
        JOIN subjects
        ON topics.subject_id = subjects.id
        WHERE topics.id = ?
    """, (topic_id,))

    topic = cursor.fetchone()

    if topic is None:
        connection.close()
        return "Topic not found", 404

    # Find the student's latest analysis for this topic.
    cursor.execute("""
        SELECT attempts.id
        FROM attempts
        JOIN responses
        ON responses.attempt_id = attempts.id
        JOIN questions
        ON responses.question_id = questions.id
        WHERE attempts.student_id = ?
        AND questions.topic_id = ?
        ORDER BY attempts.id DESC
        LIMIT 1
    """, (student_id, topic_id))

    latest_attempt = cursor.fetchone()
    confusion_score = None

    if latest_attempt is not None:

        cursor.execute("""
            SELECT
                questions.concept,
                responses.is_correct,
                responses.time_taken,
                responses.answer_changes
            FROM responses
            JOIN questions
            ON responses.question_id = questions.id
            WHERE responses.student_id = ?
            AND responses.attempt_id = ?
            AND questions.topic_id = ?
        """, (
            student_id,
            latest_attempt[0],
            topic_id
        ))

        previous_responses = cursor.fetchall()

        if len(previous_responses) > 0:
            previous_result = analyze_responses(
                previous_responses
            )

            if len(previous_result["analysis"]) > 0:
                confusion_score = max(
                    item["score"]
                    for item in previous_result["analysis"]
                )

    # Adaptive difficulty order:
    # weak -> Easy/Medium, good -> Medium/Hard, strong -> Hard first
    if confusion_score is None:
        difficulty_order = {
            "Medium": 1,
            "Easy": 2,
            "Hard": 3
        }

    elif confusion_score > 60:
        difficulty_order = {
            "Easy": 1,
            "Medium": 2,
            "Hard": 3
        }

    elif confusion_score > 30:
        difficulty_order = {
            "Medium": 1,
            "Easy": 2,
            "Hard": 3
        }

    else:
        difficulty_order = {
            "Hard": 1,
            "Medium": 2,
            "Easy": 3
        }

    cursor.execute("""
        SELECT
            id,
            question,
            option_a,
            option_b,
            option_c,
            option_d,
            difficulty
        FROM questions
        WHERE topic_id = ?
    """, (topic_id,))

    question_rows = cursor.fetchall()

    question_rows.sort(
        key=lambda question: (
            difficulty_order.get(
                question[6] or "Medium",
                2
            ),
            question[0]
        )
    )

    # Keep the current quiz compact. If fewer than 10 exist,
    # all available questions are used.
    selected_questions = question_rows[:10]

    # quiz.html already expects six values per question.
    questions = [
        question[:6]
        for question in selected_questions
    ]

    connection.close()

    if len(questions) == 0:
        return redirect(
            f"/subject/{topic[3]}/topics"
        )

    session["active_topic_id"] = topic_id
    session["adaptive_confusion_score"] = confusion_score

    return render_template(
        "quiz.html",
        questions=questions,
        topic=topic
    )
@app.route("/submit-quiz", methods=["POST"])
def submit_quiz():

    if "student_id" not in session:
        return redirect("/")

    topic_id = session.get("active_topic_id")

    if topic_id is None:
        return jsonify({
            "status": "error",
            "message": "No active topic selected"
        }), 400

    data = request.get_json()

    if not isinstance(data, list) or len(data) == 0:
        return jsonify({
            "status": "error",
            "message": "No quiz responses received"
        }), 400

    connection = sqlite3.connect("database.db")
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO attempts (student_id)
        VALUES (?)
    """, (session["student_id"],))

    attempt_id = cursor.lastrowid

    for response in data:

        question_id = response["question_id"]
        selected_answer = response["selected_answer"]
        time_taken = response["time_taken"]
        answer_changes = response["answer_changes"]

        cursor.execute("""
            SELECT correct_answer
            FROM questions
            WHERE id = ?
            AND topic_id = ?
        """, (
            question_id,
            topic_id
        ))

        question = cursor.fetchone()

        if question is None:
            continue

        correct_answer = question[0]

        is_correct = (
            1 if selected_answer == correct_answer else 0
        )

        cursor.execute("""
            INSERT INTO responses
            (
                student_id,
                question_id,
                selected_answer,
                is_correct,
                time_taken,
                answer_changes,
                attempt_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            session["student_id"],
            question_id,
            selected_answer,
            is_correct,
            time_taken,
            answer_changes,
            attempt_id
        ))

    connection.commit()
    connection.close()

    return jsonify({
        "status": "success"
    })


@app.route("/teacher-dashboard")
def teacher_dashboard():

    if "teacher_id" not in session:
        return redirect("/teacher-login")

    connection = sqlite3.connect("database.db")
    cursor = connection.cursor()

    leaderboard = []

    # Dashboard Statistics

    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM subjects")
    total_subjects = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM topics")
    total_topics = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM questions")
    total_questions = cursor.fetchone()[0] 


    # ALL STUDENTS

    cursor.execute("""
        SELECT id, name, email
        FROM students
    """)

    students = cursor.fetchall()


    student_results = []

    all_concept_scores = {}

    total_understanding = 0

    analyzed_students = 0


    for student in students:

        student_id = student[0]


        cursor.execute("""
            SELECT id
            FROM attempts
            WHERE student_id = ?
            ORDER BY id DESC
            LIMIT 1
        """, (student_id,))

        attempt = cursor.fetchone()


        if attempt is None:
            continue


        attempt_id = attempt[0]


        cursor.execute("""
            SELECT
                questions.concept,
                responses.is_correct,
                responses.time_taken,
                responses.answer_changes

            FROM responses

            JOIN questions
            ON responses.question_id = questions.id

            WHERE responses.student_id = ?
            AND responses.attempt_id = ?
        """, (
            student_id,
            attempt_id
        ))


        responses = cursor.fetchall()


        if len(responses) == 0:
            continue


        result = analyze_responses(responses)


        analyzed_students += 1

        total_understanding += (
            result["understanding_score"]
        )


        if result["understanding_score"] >= 80:

            status = "Strong"

        elif result["understanding_score"] >= 60:

            status = "Average"

        else:

            status = "Needs Attention"


        student_results.append({

    "id": student[0],

    "name": student[1],

    "email": student[2],

    "score": result["understanding_score"],

    "status": status

})
    leaderboard.append({
    "name": student[1],
    "score": result["understanding_score"]
})


    for item in result["analysis"]:

            concept = item["concept"]

            if concept not in all_concept_scores:

                all_concept_scores[concept] = []


            all_concept_scores[concept].append(
                item["score"]
            )

    leaderboard.sort(
    key=lambda student: student["score"],
    reverse=True
)

    leaderboard = leaderboard[:10]

    average_understanding = 0


    if analyzed_students > 0:

        average_understanding = round(

            total_understanding /
            analyzed_students

        )


    concept_heatmap = []

    critical_concepts = 0


    for concept, scores in all_concept_scores.items():

        average_score = round(
            sum(scores) / len(scores)
        )


        if average_score > 60:

            level = "High"

            critical_concepts += 1

        elif average_score > 30:

            level = "Medium"

        else:

            level = "Low"


        concept_heatmap.append({

            "concept": concept,

            "score": average_score,

            "level": level

        })


    concept_heatmap.sort(

        key=lambda item: item["score"],

        reverse=True

    )


    teacher_insight = None


    if len(concept_heatmap) > 0:

        highest_concept = concept_heatmap[0]


        teacher_insight = {

            "concept":
            highest_concept["concept"],

            "score":
            highest_concept["score"],

            "level":
            highest_concept["level"]

        }


    connection.close()


    return render_template(

        "teacher_dashboard.html",

        teacher_name=session["teacher_name"],

        analyzed_students=analyzed_students,

        average_understanding=
        average_understanding,

        critical_concepts=
        critical_concepts,

        student_results=
        student_results,

        concept_heatmap=
        concept_heatmap,

        teacher_insight=
        teacher_insight,

        total_students=total_students,

        total_subjects=total_subjects,

        total_topics=total_topics,

        total_questions=total_questions,
        leaderboard=leaderboard
    )
@app.route("/teacher/subjects")
def teacher_subjects():

    if "teacher_id" not in session:
        return redirect("/teacher-login")

    connection = sqlite3.connect("database.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, name
        FROM subjects
        ORDER BY name
    """)

    subjects = cursor.fetchall()

    connection.close()

    return render_template(
        "teacher_subjects.html",
        subjects=subjects
    )


@app.route("/teacher/add-subject", methods=["POST"])
def add_subject():

    if "teacher_id" not in session:
        return redirect("/teacher-login")

    subject_name = request.form["subject_name"].strip()

    if len(subject_name) < 2:
        return redirect("/teacher/subjects")

    connection = sqlite3.connect("database.db")
    cursor = connection.cursor()

    try:

        cursor.execute("""
            INSERT INTO subjects (name)
            VALUES (?)
        """, (subject_name,))

        connection.commit()

    except sqlite3.IntegrityError:
        pass

    connection.close()

    return redirect("/teacher/subjects")

@app.route("/teacher/subject/<int:subject_id>")
def teacher_subject_detail(subject_id):

    if "teacher_id" not in session:
        return redirect("/teacher-login")

    connection = sqlite3.connect("database.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, name
        FROM subjects
        WHERE id = ?
    """, (subject_id,))

    subject = cursor.fetchone()

    if subject is None:
        connection.close()
        return "Subject not found", 404

    cursor.execute("""
        SELECT id, name
        FROM topics
        WHERE subject_id = ?
        ORDER BY name
    """, (subject_id,))

    topics = cursor.fetchall()

    connection.close()

    return render_template(
        "teacher_subject_detail.html",
        subject=subject,
        topics=topics
    )


@app.route("/teacher/add-topic/<int:subject_id>",
           methods=["POST"])
def add_topic(subject_id):

    if "teacher_id" not in session:
        return redirect("/teacher-login")

    topic_name = request.form["topic_name"].strip()

    if len(topic_name) < 2:
        return redirect(
            f"/teacher/subject/{subject_id}"
        )

    connection = sqlite3.connect("database.db")
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO topics
        (subject_id, name)
        VALUES (?, ?)
    """, (
        subject_id,
        topic_name
    ))

    connection.commit()
    connection.close()

    return redirect(
        f"/teacher/subject/{subject_id}"
    )

@app.route("/teacher/topic/<int:topic_id>",
           methods=["GET", "POST"])
def teacher_topic(topic_id):

    if "teacher_id" not in session:
        return redirect("/teacher-login")

    connection = sqlite3.connect("database.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            topics.id,
            topics.name,
            subjects.name,
            subjects.id

        FROM topics

        JOIN subjects
        ON topics.subject_id = subjects.id

        WHERE topics.id = ?
    """, (topic_id,))

    topic = cursor.fetchone()

    if topic is None:
        connection.close()
        return "Topic not found", 404

    if request.method == "POST":

        question = request.form["question"].strip()

        option_a = request.form["option_a"].strip()
        option_b = request.form["option_b"].strip()
        option_c = request.form["option_c"].strip()
        option_d = request.form["option_d"].strip()

        correct_answer = request.form[
            "correct_answer"
            
        ]
        difficulty = request.form["difficulty"]

        cursor.execute("""
            INSERT INTO questions
            (
                question,
                option_a,
                option_b,
                option_c,
                option_d,
                correct_answer,
                concept,
                topic_id,
                difficulty
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?,?)
        """, (
            question,
            option_a,
            option_b,
            option_c,
            option_d,
            correct_answer,
            topic[1],
            topic_id,
            difficulty
        ))

        connection.commit()

    cursor.execute("""
    SELECT
        id,
        question,
        correct_answer,
        difficulty,
        option_a,
        option_b,
        option_c,
        option_d
    FROM questions
    WHERE topic_id = ?
    ORDER BY id DESC
""", (topic_id,))

    questions = cursor.fetchall()

    connection.close()

    return render_template(
        "teacher_topic.html",
        topic=topic,
        questions=questions
    )

@app.route("/teacher/student/<int:student_id>")
def teacher_student_detail(student_id):

    if "teacher_id" not in session:
        return redirect("/teacher-login")

    connection = sqlite3.connect("database.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, name, email
        FROM students
        WHERE id = ?
    """, (student_id,))

    student = cursor.fetchone()

    if student is None:
        connection.close()
        return "Student not found", 404

    cursor.execute("""
        SELECT id, created_at
        FROM attempts
        WHERE student_id = ?
        ORDER BY id DESC
    """, (student_id,))

    attempts = cursor.fetchall()

    attempt_history = []

    for attempt in attempts:

        attempt_id = attempt[0]
        created_at = attempt[1]

        cursor.execute("""
            SELECT
                questions.concept,
                responses.is_correct,
                responses.time_taken,
                responses.answer_changes
            FROM responses
            JOIN questions
            ON responses.question_id = questions.id
            WHERE responses.student_id = ?
            AND responses.attempt_id = ?
        """, (student_id, attempt_id))

        responses = cursor.fetchall()

        if len(responses) == 0:
            continue

        result = analyze_responses(responses)

        attempt_history.append({
            "attempt_id": attempt_id,
            "created_at": created_at,
            "score": result["understanding_score"],
            "strong_concepts": result["strong_concepts"],
            "concept_gaps": result["concept_gaps"],
            "analysis": result["analysis"]
        })

    latest_analysis = []

    if len(attempt_history) > 0:
        latest_analysis = attempt_history[0]["analysis"]

    connection.close()

    return render_template(
        "student_detail.html",
        student=student,
        attempt_history=attempt_history,
        latest_analysis=latest_analysis
    )


@app.route("/teacher/edit-subject/<int:subject_id>", methods=["POST"])
def edit_subject(subject_id):

    if "teacher_id" not in session:
        return redirect("/teacher-login")

    subject_name = request.form["subject_name"].strip()

    if len(subject_name) < 2:
        return redirect("/teacher/subjects")

    connection = sqlite3.connect("database.db")
    cursor = connection.cursor()

    try:
        cursor.execute("""
            UPDATE subjects
            SET name = ?
            WHERE id = ?
        """, (subject_name, subject_id))

        connection.commit()

    except sqlite3.IntegrityError:
        pass

    connection.close()

    return redirect("/teacher/subjects")


@app.route("/teacher/edit-topic/<int:topic_id>", methods=["POST"])
def edit_topic(topic_id):

    if "teacher_id" not in session:
        return redirect("/teacher-login")

    topic_name = request.form["topic_name"].strip()

    connection = sqlite3.connect("database.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT subject_id
        FROM topics
        WHERE id = ?
    """, (topic_id,))

    topic = cursor.fetchone()

    if topic is None:
        connection.close()
        return "Topic not found", 404

    subject_id = topic[0]

    if len(topic_name) >= 2:
        cursor.execute("""
            UPDATE topics
            SET name = ?
            WHERE id = ?
        """, (topic_name, topic_id))

        # Keep existing question concept names in sync with the topic.
        cursor.execute("""
            UPDATE questions
            SET concept = ?
            WHERE topic_id = ?
        """, (topic_name, topic_id))

        connection.commit()

    connection.close()

    return redirect(
        f"/teacher/subject/{subject_id}"
    )


@app.route("/teacher/edit-question/<int:question_id>", methods=["POST"])
def edit_question(question_id):

    if "teacher_id" not in session:
        return redirect("/teacher-login")

    question_text = request.form["question"].strip()
    option_a = request.form["option_a"].strip()
    option_b = request.form["option_b"].strip()
    option_c = request.form["option_c"].strip()
    option_d = request.form["option_d"].strip()
    correct_answer = request.form["correct_answer"]
    difficulty = request.form["difficulty"]

    connection = sqlite3.connect("database.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT topic_id
        FROM questions
        WHERE id = ?
    """, (question_id,))

    question_row = cursor.fetchone()

    if question_row is None:
        connection.close()
        return "Question not found", 404

    topic_id = question_row[0]

    cursor.execute("""
        UPDATE questions
        SET
            question = ?,
            option_a = ?,
            option_b = ?,
            option_c = ?,
            option_d = ?,
            correct_answer = ?,
            difficulty = ?
        WHERE id = ?
    """, (
        question_text,
        option_a,
        option_b,
        option_c,
        option_d,
        correct_answer,
        difficulty,
        question_id
    ))

    connection.commit()
    connection.close()

    return redirect(
        f"/teacher/topic/{topic_id}"
    )


@app.route("/teacher/delete-question/<int:question_id>", methods=["POST"])
def delete_question(question_id):

    if "teacher_id" not in session:
        return redirect("/teacher-login")

    connection = sqlite3.connect("database.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT topic_id
        FROM questions
        WHERE id = ?
    """, (question_id,))

    question = cursor.fetchone()

    if question is None:
        connection.close()
        return "Question not found", 404

    topic_id = question[0]

    # Remove old response records first so deleted questions
    # do not leave unused analysis data behind.
    cursor.execute("""
        DELETE FROM responses
        WHERE question_id = ?
    """, (question_id,))

    cursor.execute("""
        DELETE FROM questions
        WHERE id = ?
    """, (question_id,))

    connection.commit()
    connection.close()

    return redirect(
        f"/teacher/topic/{topic_id}"
    )


@app.route("/teacher/delete-topic/<int:topic_id>", methods=["POST"])
def delete_topic(topic_id):

    if "teacher_id" not in session:
        return redirect("/teacher-login")

    connection = sqlite3.connect("database.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT subject_id
        FROM topics
        WHERE id = ?
    """, (topic_id,))

    topic = cursor.fetchone()

    if topic is None:
        connection.close()
        return "Topic not found", 404

    subject_id = topic[0]

    cursor.execute("""
        SELECT id
        FROM questions
        WHERE topic_id = ?
    """, (topic_id,))

    question_ids = [
        row[0]
        for row in cursor.fetchall()
    ]

    if len(question_ids) > 0:
        placeholders = ",".join(
            "?"
            for _ in question_ids
        )

        cursor.execute(
            f"""
            DELETE FROM responses
            WHERE question_id IN ({placeholders})
            """,
            question_ids
        )

    cursor.execute("""
        DELETE FROM questions
        WHERE topic_id = ?
    """, (topic_id,))

    cursor.execute("""
        DELETE FROM topics
        WHERE id = ?
    """, (topic_id,))

    connection.commit()
    connection.close()

    return redirect(
        f"/teacher/subject/{subject_id}"
    )


@app.route("/teacher/delete-subject/<int:subject_id>", methods=["POST"])
def delete_subject(subject_id):

    if "teacher_id" not in session:
        return redirect("/teacher-login")

    connection = sqlite3.connect("database.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id
        FROM topics
        WHERE subject_id = ?
    """, (subject_id,))

    topic_ids = [
        row[0]
        for row in cursor.fetchall()
    ]

    question_ids = []

    if len(topic_ids) > 0:
        topic_placeholders = ",".join(
            "?"
            for _ in topic_ids
        )

        cursor.execute(
            f"""
            SELECT id
            FROM questions
            WHERE topic_id IN ({topic_placeholders})
            """,
            topic_ids
        )

        question_ids = [
            row[0]
            for row in cursor.fetchall()
        ]

        if len(question_ids) > 0:
            question_placeholders = ",".join(
                "?"
                for _ in question_ids
            )

            cursor.execute(
                f"""
                DELETE FROM responses
                WHERE question_id IN ({question_placeholders})
                """,
                question_ids
            )

        cursor.execute(
            f"""
            DELETE FROM questions
            WHERE topic_id IN ({topic_placeholders})
            """,
            topic_ids
        )

    cursor.execute("""
        DELETE FROM topics
        WHERE subject_id = ?
    """, (subject_id,))

    cursor.execute("""
        DELETE FROM subjects
        WHERE id = ?
    """, (subject_id,))

    connection.commit()
    connection.close()

    return redirect("/teacher/subjects")


@app.route("/teacher-logout")
def teacher_logout():

    session.pop("teacher_id", None)
    session.pop("teacher_name", None)

    return redirect("/teacher-login")

@app.route("/register", methods=["POST"])
def register():

    name = request.form["name"]
    email = request.form["email"]
    password = request.form["password"]

    connection = sqlite3.connect("database.db")
    cursor = connection.cursor()

    try:

        cursor.execute("""
            INSERT INTO students
            (name, email, password)
            VALUES (?, ?, ?)
        """, (
            name,
            email,
            password
        ))

        connection.commit()

        student_id = cursor.lastrowid

        session["student_id"] = student_id
        session["student_name"] = name

        connection.close()

        return redirect("/dashboard")

    except sqlite3.IntegrityError:

        connection.close()

        return render_template(
            "index.html",
            register_error="Email already registered"
        )
@app.route("/subjects")
def student_subjects():

    if "student_id" not in session:
        return redirect("/")

    connection = sqlite3.connect("database.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, name
        FROM subjects
        ORDER BY name
    """)

    subjects = cursor.fetchall()

    connection.close()

    return render_template(
        "student_subjects.html",
        subjects=subjects
    )


@app.route("/subject/<int:subject_id>/topics")
def student_topics(subject_id):

    if "student_id" not in session:
        return redirect("/")

    connection = sqlite3.connect("database.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, name
        FROM subjects
        WHERE id = ?
    """, (subject_id,))

    subject = cursor.fetchone()

    if subject is None:
        connection.close()
        return "Subject not found", 404

    cursor.execute("""
        SELECT
            topics.id,
            topics.name,
            COUNT(questions.id)

        FROM topics

        LEFT JOIN questions
        ON questions.topic_id = topics.id

        WHERE topics.subject_id = ?

        GROUP BY topics.id, topics.name

        ORDER BY topics.name
    """, (subject_id,))

    topics = cursor.fetchall()

    connection.close()

    return render_template(
        "student_topics.html",
        subject=subject,
        topics=topics
    )

if __name__ == "__main__":

    create_database()

    app.run(debug=True)
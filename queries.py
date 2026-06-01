import psycopg2
from tabulate import tabulate

DB_CONFIG = {
    "dbname": "university",
    "user": "uni_user",
    "password": "uni_pass",
    "host": "localhost",
    "port": 5432,
}

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def print_query(title, query, params=None):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(query, params or ())
    rows = cur.fetchall()
    colnames = [desc[0] for desc in cur.description]
    print(f"\n=== {title} ===")
    print(tabulate(rows, headers=colnames, tablefmt="psql"))
    cur.close()
    conn.close()

if __name__ == "__main__":
    # 1) Старости
    print_query(
        "Старости (відсортовані за прізвищем)",
        """
        SELECT last_name, first_name, middle_name, faculty, group_name, course
        FROM students
        WHERE is_headman = TRUE
        ORDER BY last_name;
        """
    )

    # 2) Середній бал кожного студента
    print_query(
        "Середній бал кожного студента",
        """
        SELECT s.last_name, s.first_name, s.group_name, AVG(e.grade) AS avg_grade
        FROM students s
        JOIN exam_results e ON e.student_id = s.id
        GROUP BY s.id
        ORDER BY avg_grade DESC;
        """
    )

    # 3) Загальна кількість годин по кожному предмету
    print_query(
        "Загальна кількість годин по кожному предмету",
        """
        SELECT name, hours_per_semester * semesters_count AS total_hours
        FROM subjects
        ORDER BY name;
        """
    )

    # 4) Успішність по предмету
    subject_name = "Програмування"
    print_query(
        f"Успішність студентів по предмету: {subject_name}",
        """
        SELECT s.last_name, s.first_name, subj.name, e.grade
        FROM exam_results e
        JOIN students s ON s.id = e.student_id
        JOIN subjects subj ON subj.id = e.subject_id
        WHERE subj.name = %s
        ORDER BY s.last_name;
        """,
        (subject_name,)
    )

    # 5) Кількість студентів на кожному факультеті
    print_query(
        "Кількість студентів на кожному факультеті",
        """
        SELECT faculty, COUNT(*) AS students_count
        FROM students
        GROUP BY faculty
        ORDER BY faculty;
        """
    )

    # 6) Оцінки кожного студента по кожному предмету
    print_query(
        "Оцінки кожного студента по кожному предмету",
        """
        SELECT s.last_name, s.first_name, subj.name AS subject, e.grade
        FROM exam_results e
        JOIN students s ON s.id = e.student_id
        JOIN subjects subj ON subj.id = e.subject_id
        ORDER BY s.last_name, subj.name;
        """
    )

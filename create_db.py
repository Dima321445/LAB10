import psycopg2
from faker import Faker
import random

DB_CONFIG = {
    "dbname": "university",
    "user": "uni_user",
    "password": "uni_pass",
    "host": "localhost",
    "port": 5432,
}

fake = Faker("uk_UA")

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def create_tables():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        DROP TABLE IF EXISTS exam_results;
        DROP TABLE IF EXISTS subjects;
        DROP TABLE IF EXISTS students;
    """)

    cur.execute("""
        CREATE TABLE students (
            id SERIAL PRIMARY KEY,
            last_name VARCHAR(50),
            first_name VARCHAR(50),
            middle_name VARCHAR(50),
            address TEXT,
            phone VARCHAR(20),
            course INT CHECK (course BETWEEN 1 AND 4),
            faculty VARCHAR(100),
            group_name VARCHAR(20),
            is_headman BOOLEAN DEFAULT FALSE
        );
    """)

    cur.execute("""
        CREATE TABLE subjects (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100),
            hours_per_semester INT,
            semesters_count INT
        );
    """)

    cur.execute("""
        CREATE TABLE exam_results (
            id SERIAL PRIMARY KEY,
            exam_date DATE,
            student_id INT REFERENCES students(id),
            subject_id INT REFERENCES subjects(id),
            grade INT CHECK (grade BETWEEN 2 AND 5)
        );
    """)

    conn.commit()
    cur.close()
    conn.close()

def seed_data():
    conn = get_connection()
    cur = conn.cursor()

    subjects = [
        ("Математика", 60, 2),
        ("Програмування", 90, 3),
        ("Бази даних", 75, 2),
    ]
    for name, hours, sems in subjects:
        cur.execute(
            "INSERT INTO subjects (name, hours_per_semester, semesters_count) VALUES (%s, %s, %s)",
            (name, hours, sems)
        )

    faculties = [
        "аграрного менеджменту",
        "економіки",
        "інформаційних технологій",
    ]
    students_ids = []
    for i in range(11):
        cur.execute("""
            INSERT INTO students
            (last_name, first_name, middle_name, address, phone, course, faculty, group_name, is_headman)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
            RETURNING id;
        """, (
            fake.last_name(),
            fake.first_name(),
            fake.middle_name(),
            fake.address(),
            fake.phone_number(),
            random.randint(1, 4),
            random.choice(faculties),
            f"КІ{random.randint(1,4)}4011бск",
            i == 0
        ))
        students_ids.append(cur.fetchone()[0])

    cur.execute("SELECT id FROM subjects;")
    subject_ids = [row[0] for row in cur.fetchall()]

    for student_id in students_ids:
        for subject_id in subject_ids:
            cur.execute("""
                INSERT INTO exam_results (exam_date, student_id, subject_id, grade)
                VALUES (CURRENT_DATE, %s, %s, %s);
            """, (student_id, subject_id, random.randint(2, 5)))

    conn.commit()
    cur.close()
    conn.close()

if __name__ == "__main__":
    create_tables()
    seed_data()
    print("✅ База даних створена і заповнена.")

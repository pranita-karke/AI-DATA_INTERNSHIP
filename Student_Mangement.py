import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="grades_db"
    )

def assign_grade(score):
    if score >= 90:
        return "A"
    elif score >= 80:
        return "B"
    elif score >= 70:
        return "C"
    elif score >= 60:
        return "D"
    else:
        return "F"

conn = get_connection()
cursor = conn.cursor()


cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(255),
    subject VARCHAR(100),
    score INT,
    grade VARCHAR(2),
    passed BOOLEAN
)
""")

conn.commit()


students = [
    ("Ananya", "Math", 82),
    ("Sarita", "Science", 90),
    ("Ramesh", "Math", 40),
    ("Nichhal", "English", 77),
    ("Prerana", "Science", 69),
    ("Sumana", "Math", 56),
    ("Kiraneshwor", "English", 82),
    ("Reema", "Science", 70),
    ("Anisha", "Math", 35),
    ("Mayabi", "English", 93),
    ("Bishal", "Science", 65),
    ("Surant", "Math", 76),
    ("Geeta", "English", 82),
    ("Harry", "Science", 45),
    ("Niresh", "Math", 90)
]

for name, subject, score in students:
    cursor.execute("SELECT * FROM students WHERE name=%s", (name,))
    if cursor.fetchone():
        print(f"Duplicate skipped: {name}")
        continue

    cursor.execute("""
        INSERT INTO students (name, subject, score)
        VALUES (%s, %s, %s)
    """, (name, subject, score))

conn.commit()


cursor.execute("SELECT id, score FROM students")
rows = cursor.fetchall()

for student_id, score in rows:
    grade = assign_grade(score)
    cursor.execute("""
        UPDATE students
        SET grade=%s
        WHERE id=%s
    """, (grade, student_id))

conn.commit()

try:
    cursor.execute("ALTER TABLE students ADD passed BOOLEAN")
    conn.commit()
except:
    print("Column 'passed' already exists, skipping ALTER TABLE")

cursor.execute("""
UPDATE students
SET passed = CASE
    WHEN score >= 50 THEN TRUE
    ELSE FALSE
END
""")

conn.commit()


cursor.execute("DELETE FROM students WHERE score < 50")
conn.commit()


cursor.execute("SELECT * FROM students")
print("\nFINAL STUDENT TABLE")
for row in cursor.fetchall():
    print(row)

cursor.execute("""
SELECT grade, COUNT(*) 
FROM students
GROUP BY grade
ORDER BY grade ASC
""")

print("\nGRADE DISTRIBUTION")
for row in cursor.fetchall():
    print(row)

cursor.close()
conn.close()
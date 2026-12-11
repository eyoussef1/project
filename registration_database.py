import sqlite3

from student import Student
from course import Course


class RegistrationDatabase:
    """Handles all SQLite operations for the
    College Registration System."""

    def __init__(self, db_name='registration.db'):
        self.__conn = sqlite3.connect(db_name)
        self.__conn.execute('PRAGMA foreign_keys = ON')
        self.__cur = self.__conn.cursor()
        self.__create_tables()

    def __create_tables(self):
        self.__cur.execute('''
            CREATE TABLE IF NOT EXISTS Students (
                StudentID INTEGER PRIMARY KEY,
                Name TEXT NOT NULL,
                Major TEXT NOT NULL)''')
        self.__cur.execute('''
            CREATE TABLE IF NOT EXISTS Courses (
                CourseID INTEGER PRIMARY KEY,
                Title TEXT NOT NULL,
                Department TEXT NOT NULL,
                Credits INTEGER NOT NULL)''')
        self.__cur.execute('''
            CREATE TABLE IF NOT EXISTS Enrollments (
                EnrollmentID INTEGER PRIMARY KEY
                    AUTOINCREMENT,
                StudentID INTEGER NOT NULL,
                CourseID INTEGER NOT NULL,
                EnrollDate TEXT NOT NULL,
                UNIQUE (StudentID, CourseID),
                FOREIGN KEY (StudentID)
                    REFERENCES Students (StudentID),
                FOREIGN KEY (CourseID)
                    REFERENCES Courses (CourseID))''')
        self.__conn.commit()

    def add_student(self, student):
        sql = ('INSERT INTO Students '
               '(StudentID, Name, Major) '
               'VALUES (?, ?, ?)')
        self.__cur.execute(sql, (
            student.get_student_id(),
            student.get_name(),
            student.get_major()))

    def update_student(self, student):
        sql = ('UPDATE Students '
               'SET Name = ?, Major = ? '
               'WHERE StudentID = ?')
        self.__cur.execute(sql, (
            student.get_name(),
            student.get_major(),
            student.get_student_id()))

    def student_exists(self, student_id):
        sql = ('SELECT 1 FROM Students '
               'WHERE StudentID = ?')
        self.__cur.execute(sql, (student_id,))
        return self.__cur.fetchone() is not None

    def get_all_students(self):
        sql = ('SELECT StudentID, Name, Major '
               'FROM Students '
               'ORDER BY StudentID')
        self.__cur.execute(sql)
        rows = self.__cur.fetchall()

        students = []
        for row in rows:
            student = Student(row[0], row[1], row[2])
            students.append(student)
        return students

    def add_course(self, course):
        sql = ('INSERT INTO Courses '
               '(CourseID, Title, Department, Credits) '
               'VALUES (?, ?, ?, ?)')
        self.__cur.execute(sql, (
            course.get_course_id(),
            course.get_title(),
            course.get_department(),
            course.get_credits()))

    def update_course(self, course):
        sql = ('UPDATE Courses '
               'SET Title = ?, Department = ?, '
               'Credits = ? '
               'WHERE CourseID = ?')
        self.__cur.execute(sql, (
            course.get_title(),
            course.get_department(),
            course.get_credits(),
            course.get_course_id()))

    def course_exists(self, course_id):
        sql = ('SELECT 1 FROM Courses '
               'WHERE CourseID = ?')
        self.__cur.execute(sql, (course_id,))
        return self.__cur.fetchone() is not None

    def get_all_courses(self):
        sql = ('SELECT CourseID, Title, Department, '
               'Credits '
               'FROM Courses '
               'ORDER BY CourseID')
        self.__cur.execute(sql)
        rows = self.__cur.fetchall()

        courses = []
        for row in rows:
            course = Course(row[0], row[1], row[2], row[3])
            courses.append(course)
        return courses

    def add_enrollment(self, enrollment):
        sql = ('INSERT INTO Enrollments '
               '(StudentID, CourseID, EnrollDate) '
               'VALUES (?, ?, ?)')
        self.__cur.execute(sql, (
            enrollment.get_student_id(),
            enrollment.get_course_id(),
            enrollment.get_enroll_date()))
        self.__conn.commit()

    def get_all_enrollments(self):
        sql = ('SELECT Students.Name, Courses.Title '
               'FROM Enrollments, Students, Courses '
               'WHERE Enrollments.StudentID = '
               'Students.StudentID '
               'AND Enrollments.CourseID = '
               'Courses.CourseID '
               'ORDER BY Enrollments.EnrollmentID')
        self.__cur.execute(sql)
        return self.__cur.fetchall()

    def get_students_in_course(self, course_id):
        sql = ('SELECT Title FROM Courses '
               'WHERE CourseID = ?')
        self.__cur.execute(sql, (course_id,))
        row = self.__cur.fetchone()
        if row is None:
            return (None, [])

        sql = ('SELECT Students.Name '
               'FROM Students, Enrollments '
               'WHERE Students.StudentID = '
               'Enrollments.StudentID '
               'AND Enrollments.CourseID = ? '
               'ORDER BY Students.Name')
        self.__cur.execute(sql, (course_id,))
        rows = self.__cur.fetchall()

        names = []
        for r in rows:
            names.append(r[0])
        return (row[0], names)

    def get_courses_for_student(self, student_id):
        sql = ('SELECT Name FROM Students '
               'WHERE StudentID = ?')
        self.__cur.execute(sql, (student_id,))
        row = self.__cur.fetchone()
        if row is None:
            return (None, [])

        sql = ('SELECT Courses.Title '
               'FROM Courses, Enrollments '
               'WHERE Courses.CourseID = '
               'Enrollments.CourseID '
               'AND Enrollments.StudentID = ? '
               'ORDER BY Courses.CourseID')
        self.__cur.execute(sql, (student_id,))
        rows = self.__cur.fetchall()

        titles = []
        for r in rows:
            titles.append(r[0])
        return (row[0], titles)

    def commit(self):
        self.__conn.commit()

    def rollback(self):
        self.__conn.rollback()

    def close(self):
        self.__conn.close()

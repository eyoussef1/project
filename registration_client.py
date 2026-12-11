import sqlite3
import pickle
import datetime

from registration_database import RegistrationDatabase
from data_loader import DataLoader
from enrollment import Enrollment

DATABASE_NAME = 'registration.db'
STUDENTS_FILE = 'data/students.dat'
COURSES_FILE = 'data/courses.dat'


def main():
    db = RegistrationDatabase(DATABASE_NAME)
    loader = DataLoader(db)

    load_students(loader, db)
    load_courses(loader, db)

    choice = ''
    while choice != '7':
        display_menu()
        choice = input('Enter your choice: ').strip()

        if choice == '1':
            enroll_student(db)
        elif choice == '2':
            view_all_students(db)
        elif choice == '3':
            view_all_courses(db)
        elif choice == '4':
            view_all_enrollments(db)
        elif choice == '5':
            view_students_in_course(db)
        elif choice == '6':
            view_courses_for_student(db)
        elif choice == '7':
            print('\nGoodbye!')
        else:
            print('Invalid choice. Please try again.')

    db.close()


def display_menu():
    """Print the numbered menu of available actions."""
    print('\n----- College Registration Menu -----')
    print('1. Enroll a Student in a Course')
    print('2. View All Students')
    print('3. View All Courses')
    print('4. View All Enrollments')
    print('5. View All Students in a Course')
    print('6. View All Courses for a Student')
    print('7. Exit')


def read_int(prompt):
    """Prompt the user and return the input as an int, or None if invalid."""
    try:
        return int(input(prompt))
    except ValueError:
        print('Invalid input. Please enter a whole number.')
        return None


def load_students(loader, db):
    """Load STUDENTS_FILE and print how many rows were added and updated."""
    try:
        inserted, updated = loader.load_students(STUDENTS_FILE)
        print(f'{inserted} new student record(s) added, '
              f'{updated} existing record(s) updated.')
    except (sqlite3.Error, OSError, pickle.UnpicklingError, EOFError, ValueError) as error:
        db.rollback()
        print(f'Could not load students: {error}')


def load_courses(loader, db):
    """Load COURSES_FILE and print how many rows were added and updated."""
    try:
        inserted, updated = loader.load_courses(COURSES_FILE)
        print(f'{inserted} new course record(s) added, '
              f'{updated} existing record(s) updated.')
    except (sqlite3.Error, OSError, pickle.UnpicklingError, EOFError, ValueError) as error:
        db.rollback()
        print(f'Could not load courses: {error}')


def enroll_student(db):
    """Enroll a student in a course after checking that both IDs exist."""
    view_all_students(db)
    view_all_courses(db)

    student_id = read_int('Enter StudentID: ')
    course_id = read_int('Enter CourseID: ')

    if student_id is None or course_id is None:
        return

    if not db.student_exists(student_id):
        print(f'Student ID {student_id} does not exist.')
        return

    if not db.course_exists(course_id):
        print(f'Course ID {course_id} does not exist.')
        return

    enrollment = Enrollment(None, student_id, course_id,
                            str(datetime.date.today()))

    try:
        db.add_enrollment(enrollment)
        print('Enrollment added!')
    except sqlite3.IntegrityError:
        db.rollback()
        print('This student is already enrolled in that course.')
    except sqlite3.Error as error:
        db.rollback()
        print(f'Database error: {error}')


def view_all_students(db):
    """Print every student in the database."""
    students = db.get_all_students()

    print('--- Students ---')
    for student in students:
        print(student)
    print('-' * 18)
    print()


def view_all_courses(db):
    """Print every course in the database."""
    courses = db.get_all_courses()

    print('--- Courses ---')
    for course in courses:
        print(course)
    print('-' * 18)
    print()


def view_all_enrollments(db):
    """Print every enrollment as "Student: ...   Course: ..."."""
    enrollments = db.get_all_enrollments()

    print('\nAll Enrollments:')
    if not enrollments:
        print('(none)')
    for student_name, course_title in enrollments:
        print(f'Student: {student_name:<20} Course: {course_title}')


def view_students_in_course(db):
    """Print every student enrolled in the chosen course."""
    view_all_courses(db)
    course_id = read_int('Enter CourseID: ')

    if course_id is None:
        return

    title, names = db.get_students_in_course(course_id)

    if title is None:
        print(f'Course ID {course_id} does not exist.')
    elif not names:
        print(f'No students are enrolled in {title}.')
    else:
        print('\nStudents in Course:')
        print(f'Course: {title}')
        for name in names:
            print(f'- {name}')


def view_courses_for_student(db):
    """Print every course the chosen student is enrolled in."""
    view_all_students(db)
    student_id = read_int('Enter StudentID: ')

    if student_id is None:
        return

    name, titles = db.get_courses_for_student(student_id)

    if name is None:
        print(f'Student ID {student_id} does not exist.')
    elif not titles:
        print(f'{name} is not enrolled in any course.')
    else:
        print('\nCourses for Student:')
        print(f'Student: {name}')
        for title in titles:
            print(f'- {title}')


if __name__ == '__main__':
    main()

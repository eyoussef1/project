class Student:
    """Represents one row of the Students table."""

    def __init__(self, student_id, name, major):
        self.__student_id = student_id
        self.__name = name
        self.__major = major

    def get_student_id(self):
        return self.__student_id

    def get_name(self):
        return self.__name

    def get_major(self):
        return self.__major

    def set_name(self, name):
        self.__name = name

    def set_major(self, major):
        self.__major = major

    def __str__(self):
        return (f"ID: {self.__student_id}, "
                f"Name: {self.__name}, "
                f"Major: {self.__major}")

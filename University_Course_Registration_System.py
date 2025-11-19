from datetime import datetime
from abc import ABC, abstractmethod
from typing import List, Dict

class Person:
    def __init__(self, person_id: str, name: str, email: str, phone: str = None):
        self._person_id = person_id
        self._name = name
        self._email = email
        self._phone = phone
        self._role = None

    @property
    def person_id(self) -> str:
        return self._person_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str):
        self._email = value

    @property
    def phone(self) -> str:
        return self._phone

    @phone.setter
    def phone(self, value: str):
        self._phone = value

    def display_info(self):
        print(f"ID: {self.person_id}, Name: {self.name}, Email: {self.email}, Phone: {self.phone}")

    def update_contact(self, email: str, phone: str):
        self.email = email
        self.phone = phone
        print(f"{self.name}'s contact updated.")


class GradeCalculator:
    @staticmethod
    def calculate_gpa(grades: Dict[str, str]) -> float:
        grade_points = {
            "A": 4.0, "B": 3.0, "C": 2.0, "D": 1.0, "E": 0.0
        }
        total_points = sum(grade_points.get(grade, 0.0) for grade in grades.values())
        return round(total_points / len(grades), 2) if grades else 0.0

    @staticmethod
    def calculate_attendance_rate(attendance: Dict[str, List[bool]]) -> float:
        if not attendance:
            return 0.0
        
        total_days = sum(len(records) for records in attendance.values())
        attended_days = sum(sum(1 for record in records if record) for records in attendance.values())
        return (attended_days / total_days) * 100 if total_days > 0 else 0.0

    @staticmethod
    def evaluate_performance(gpa: float, attendance_rate: float) -> str:
        if gpa >= 3.5 and attendance_rate >= 90:
            return "Excellent performance!"
        elif gpa < 2.0 or attendance_rate < 60:
            return "Warning: Poor performance"
        return "Satisfactory performance"


class AttendanceRecord:
    def __init__(self):
        self._records: Dict[str, List[bool]] = {}

    def add_attendance(self, course_code: str, attendance: List[bool]):
        self._records[course_code] = attendance

    def get_attendance_rate(self, course_code: str = None) -> float:
        if course_code:
            records = self._records.get(course_code, [])
            attended = sum(1 for record in records if record)
            return (attended / len(records)) * 100 if records else 0.0
        return GradeCalculator.calculate_attendance_rate(self._records)

    def get_records(self) -> Dict[str, List[bool]]:
        return self._records.copy()


class Student(Person):
    def __init__(self, student_id: str, name: str, email: str, phone: str = None):
        super().__init__(student_id, name, email, phone)
        self._role = "Student"
        self._courses: List['Course'] = []
        self._grades: Dict[str, str] = {}
        self._attendance = AttendanceRecord()
        self._last_login = datetime.now()

    @property
    def courses(self) -> List['Course']:
        return self._courses.copy()

    @property
    def grades(self) -> Dict[str, str]:
        return self._grades.copy()

    def register_course(self, course: 'Course'):
        if not any(c.code == course.code for c in self._courses):
            self._courses.append(course)
            print(f"{self.name} registered for {course.title}")

    def add_grade(self, course_code: str, grade: str):
        self._grades[course_code] = grade

    def add_attendance(self, course_code: str, attendance: List[bool]):
        self._attendance.add_attendance(course_code, attendance)

    def calculate_performance(self) -> float:
        gpa = GradeCalculator.calculate_gpa(self._grades)
        attendance_rate = self._attendance.get_attendance_rate()
        
        print(f"GPA: {gpa}, Attendance: {attendance_rate:.1f}%")
        performance = GradeCalculator.evaluate_performance(gpa, attendance_rate)
        print(performance)
        
        return gpa


class Course:
    def __init__(self, code: str, title: str, credit_hours: int, lecturer: 'Lecturer' = None):
        self._code = code
        self._title = title
        self._credit_hours = credit_hours
        self._lecturer = lecturer
        self._students: List[Student] = []

    @property
    def code(self) -> str:
        return self._code

    @property
    def title(self) -> str:
        return self._title

    @property
    def credit_hours(self) -> int:
        return self._credit_hours

    @property
    def lecturer(self) -> 'Lecturer':
        return self._lecturer

    @lecturer.setter
    def lecturer(self, value: 'Lecturer'):
        self._lecturer = value

    def enroll_student(self, student: Student):
        if student not in self._students:
            self._students.append(student)
            student.register_course(self)
            print(f"{student.name} added to {self.title}")

    def display_details(self):
        lecturer_name = self.lecturer.name if self.lecturer else 'TBA'
        print(f"{self.code}: {self.title}, Credits: {self.credit_hours}, Lecturer: {lecturer_name}")
        print("Enrolled students:")
        for student in self._students:
            print(f"- {student.name}")


class Lecturer(Person):
    def __init__(self, staff_id: str, name: str, email: str, department: str):
        super().__init__(staff_id, name, email)
        self._role = "Lecturer"
        self._department = department
        self._courses: List[Course] = []

    @property
    def department(self) -> str:
        return self._department

    def assign_course(self, course: Course):
        if course not in self._courses:
            self._courses.append(course)
            course.lecturer = self
            print(f"{self.name} assigned to {course.title}")

    def submit_grades(self, course: Course, grades: Dict[Student, str]):
        for student, grade in grades.items():
            if student in course._students:
                student.add_grade(course.code, grade)
                print(f"Assigned grade {grade} to {student.name} for {course.code}")

    def print_summary(self):
        print(f"Lecturer: {self.name}")
        for course in self._courses:
            print(f"Teaching: {course.title} ({len(course._students)} students)")


class ReportGenerator:
    @staticmethod
    def generate_course_report(courses: List[Course]):
        for course in courses:
            course.display_details()

    @staticmethod
    def generate_lecturer_report(lecturers: List[Lecturer]):
        for lecturer in lecturers:
            lecturer.print_summary()

    @staticmethod
    def generate_student_report(students: List[Student]):
        for student in students:
            student.calculate_performance()


class Registrar:
    def __init__(self):
        self._students: List[Student] = []
        self._courses: List[Course] = []
        self._lecturers: List[Lecturer] = []

    def add_student(self, student: Student):
        self._students.append(student)
        print(f"Added student {student.name}")

    def add_course(self, course: Course):
        self._courses.append(course)

    def add_lecturer(self, lecturer: Lecturer):
        self._lecturers.append(lecturer)

    def full_report(self):
        print("=== Full University Report ===")
        ReportGenerator.generate_course_report(self._courses)
        ReportGenerator.generate_lecturer_report(self._lecturers)
        ReportGenerator.generate_student_report(self._students)


def setup_sample_data():
    registrar = Registrar()

    # Create courses
    course1 = Course("CS101", "Intro to Programming", 3)
    course2 = Course("CS201", "Data Structures", 4)

    # Create lecturer
    lecturer = Lecturer("L001", "Dr. Smith", "smith@uni.com", "CS")
    registrar.add_lecturer(lecturer)

    # Create students
    student1 = Student("S001", "Alice", "alice@uni.com")
    student2 = Student("S002", "Bob", "bob@uni.com")
    registrar.add_student(student1)
    registrar.add_student(student2)

    # Assign lecturer to course
    lecturer.assign_course(course1)
    
    # Enroll students
    course1.enroll_student(student1)
    course1.enroll_student(student2)
    
    # Submit grades
    grades = {student1: "A", student2: "B"}
    lecturer.submit_grades(course1, grades)

    # Add attendance
    student1.add_attendance("CS101", [True, True, False, True])
    student2.add_attendance("CS101", [True, False, True, False])

    # Add courses to registrar
    registrar.add_course(course1)
    registrar.add_course(course2)
    
    return registrar


def main():
    registrar = setup_sample_data()
    registrar.full_report()


if __name__ == "__main__":
    main()
import json

with open("data/courses.json", "r") as file:
    COURSES = json.load(file)


def get_course_info(course_code: str):
    course = COURSES.get(course_code.upper())

    if course is None:
        return {"error": "Course not found"}

    return course

# print(get_course_info("CS301"))

def check_prerequisites(course_code: str, completed_courses: list[str]):
    course = COURSES.get(course_code.upper())

    if course is None:
        return {"error": "Course not found"}

    prerequisites = course["prerequisites"]

    missing = [
        prerequisite
        for prerequisite in prerequisites
        if prerequisite not in completed_courses
    ]

    return {
        "course": course["name"],
        "eligible": len(missing) == 0,
        "completed_prerequisites": [
            p for p in prerequisites if p not in missing
        ],
        "missing_prerequisites": missing
    }
    
# print(check_prerequisites("CS301",["CS101", "CS201"]))

GRADE_POINTS = {
    "A": 4.0,
    "A-": 3.7,
    "B+": 3.3,
    "B": 3.0,
    "B-": 2.7,
    "C+": 2.3,
    "C": 2.0,
    "D": 1.0,
    "F": 0.0
}


def calculate_gpa(grades: dict):
    total_points = 0
    total_credits = 0

    for course_code, grade in grades.items():

        course = COURSES.get(course_code.upper())

        if course is None:
            return {"error": f"Unknown course: {course_code}"}

        grade = grade.upper()

        if grade not in GRADE_POINTS:
            return {"error": f"Invalid grade: {grade}"}

        credits = course["credits"]

        total_points += GRADE_POINTS[grade] * credits
        total_credits += credits

    if total_credits == 0:
        return {"error": "No courses provided"}

    return {
        "gpa": round(total_points / total_credits, 2),
        "total_credits": total_credits
    }
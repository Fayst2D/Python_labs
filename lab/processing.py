from typing import List, Dict, Tuple
from .models import Student
from .errors import DataValidationError, NotFoundError


def index_by_id(students: List[Student]) -> Dict[int, Student]:
    return {s.student_id: s for s in students}


def add_student(students: List[Student], new_student: Student) -> None:
    idx = index_by_id(students)
    if new_student.student_id in idx:
        raise DataValidationError(f"Студент с id={new_student.student_id} уже существует")
    students.append(new_student)


def remove_student_by_id(students: List[Student], student_id: int) -> None:
    for i, s in enumerate(students):
        if s.student_id == student_id:
            students.pop(i)
            return
    raise NotFoundError(f"Студент с id={student_id} не найден")


def update_student_grades(students: List[Student], student_id: int, grades: List[int]) -> None:
    for s in students:
        if s.student_id == student_id:
            s.grades = validate_grades(grades)
            return
    raise NotFoundError(f"Студент с id={student_id} не найден")


def validate_grades(grades: List[int]) -> List[int]:
    for g in grades:
        if not isinstance(g, int):
            raise DataValidationError(f"Оценка должна быть целым числом: {g}")
        if not (0 <= g <= 100):
            raise DataValidationError(f"Оценка вне диапазона 0..100: {g}")
    return grades


def parse_grades_input(raw: str) -> List[int]:
    """
    Парсинг строкового ввода вида: "78, 80,95" -> [78,80,95]
    Пустая строка -> []
    """
    raw = raw.strip()
    if not raw:
        return []
    parts = [p.strip() for p in raw.split(",")]
    grades: List[int] = []
    for p in parts:
        try:
            g = int(p)
        except ValueError:
            raise DataValidationError(f"Оценка должна быть целым числом, получено: {p}")
        if not (0 <= g <= 100):
            raise DataValidationError(f"Оценка вне диапазона 0..100: {g}")
        grades.append(g)
    return grades


def overall_average(students: List[Student]) -> float:
    """Средний балл по всей группе (по всем оценкам всех студентов)."""
    all_grades = [g for s in students for g in s.grades]
    if not all_grades:
        return 0.0
    return sum(all_grades) / len(all_grades)


def filter_by_min_average(students: List[Student], min_avg: float) -> List[Student]:
    return [s for s in students if s.average >= min_avg]


def sort_students(students: List[Student], by: str = "avg") -> List[Student]:
    """
    by: "avg" | "name" | "id"
    """
    if by == "avg":
        return sorted(students, key=lambda s: (-s.average, s.name.lower()))
    if by == "name":
        return sorted(students, key=lambda s: s.name.lower())
    if by == "id":
        return sorted(students, key=lambda s: s.student_id)
    raise DataValidationError(f"Неизвестный ключ сортировки: {by}")


def group_stats(students: List[Student]) -> Dict[str, object]:
    """
    Возвращает статистику:
    - count: число студентов
    - overall_avg: средний балл по группе
    - best: (id, name, avg) студента с максимальным средним
    - worst: (id, name, avg) студента с минимальным средним
    """
    n = len(students)
    oavg = overall_average(students)
    if n == 0:
        best = None
        worst = None
    else:
        sorted_by_avg = sort_students(students, by="avg")
        best_s = sorted_by_avg[0]
        worst_s = sorted_by_avg[-1]
        best = (best_s.student_id, best_s.name, round(best_s.average, 2))
        worst = (worst_s.student_id, worst_s.name, round(worst_s.average, 2))
    return {
        "count": n,
        "overall_avg": round(oavg, 2),
        "best": best,
        "worst": worst,
    }

import csv
import os
from typing import List, Tuple
from .models import Student
from .errors import DataValidationError, FileFormatError, LabError


def _has_header(row: list) -> bool:
    if not row:
        return False
    a = row[0].strip().lower()
    b = row[1].strip().lower() if len(row) > 1 else ""
    return ("id" in a) or ("name" in b)


def read_students_csv(path: str) -> List[Student]:
    """
    Чтение CSV:
    - Поддерживает хедер (id,name,grade1,...), который определяется эвристикой.
    - Бросает DataValidationError при некорректной строке.
    - Бросает FileNotFoundError/PermissionError — пробрасываются выше.
    """
    students: List[Student] = []
    with open(path, "r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        try:
            first_row = next(reader)
        except StopIteration:
            return []

        line_no = 1
        start_line = 1
        if _has_header(first_row):
            # Проверка минимального формата
            if len(first_row) < 2:
                raise FileFormatError("Хедер должен содержать минимум две колонки: id,name")
            line_no += 1
        else:
            # Нет хедера — парсим первую строку как данные
            student = Student.from_csv_row(first_row, line_no)
            students.append(student)
            line_no += 1

        for row in reader:
            if not any(cell.strip() for cell in row):
                line_no += 1
                continue
            student = Student.from_csv_row(row, line_no)
            students.append(student)
            line_no += 1

    return students


def write_students_csv(path: str, students: List[Student]) -> Tuple[str, int]:
    """
    Запись CSV:
    - Генерирует колонки grade1..gradeN по максимальному числу оценок у студентов.
    - Возвращает (абсолютный путь, число записанных строк).
    """
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    max_grades = max((len(s.grades) for s in students), default=0)
    header = ["id", "name"] + [f"grade{i+1}" for i in range(max_grades)]
    abs_path = os.path.abspath(path)
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        for s in students:
            writer.writerow(s.to_csv_row(max_grades))
    return abs_path, len(students)


def write_top_students_csv(path: str, students: List[Student], top_n: int) -> Tuple[str, int]:
    """
    Экспорт ТОП-N студентов по среднему баллу.
    """
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    sorted_students = sorted(students, key=lambda s: (-s.average, s.name.lower()))
    top = sorted_students[:max(0, top_n)]
    header = ["id", "name", "average", "grades"]
    abs_path = os.path.abspath(path)
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        for s in top:
            writer.writerow([s.student_id, s.name, f"{s.average:.2f}", " ".join(map(str, s.grades))])
    return abs_path, len(top)

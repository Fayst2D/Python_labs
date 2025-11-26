import pytest
from lab2.lab.models import Student
from lab2.lab import processing
from lab2.lab.errors import DataValidationError, NotFoundError


def test_parse_grades_input_valid_and_empty():
    assert processing.parse_grades_input("78, 80,95") == [78, 80, 95]
    assert processing.parse_grades_input("   ") == []


@pytest.mark.parametrize("text", ["78,a", "101", "-1"])
def test_parse_grades_input_invalid(text):
    with pytest.raises(DataValidationError):
        processing.parse_grades_input(text)


def test_validate_grades_invalid():
    with pytest.raises(DataValidationError):
        processing.validate_grades([50, "x"])  # не int
    with pytest.raises(DataValidationError):
        processing.validate_grades([0, 101])   # вне диапазона


def test_add_remove_update_and_index(sample_students):
    students = list(sample_students)
    # add
    processing.add_student(students, Student(10, "Новый", [70, 80]))
    assert any(s.student_id == 10 for s in students)
    # duplicate
    with pytest.raises(DataValidationError):
        processing.add_student(students, Student(10, "Дубликат", []))
    # update
    processing.update_student_grades(students, 10, [100])
    s10 = next(s for s in students if s.student_id == 10)
    assert s10.grades == [100]
    # remove
    processing.remove_student_by_id(students, 10)
    assert all(s.student_id != 10 for s in students)
    # remove not found
    with pytest.raises(NotFoundError):
        processing.remove_student_by_id(students, 999)


def test_sort_filter_stats(sample_students):
    students = list(sample_students)
    # sort by avg (desc)
    by_avg = processing.sort_students(students, by="avg")
    assert [s.student_id for s in by_avg] == [3, 1, 2]  # 90.0, 85.0, 70.0
    # sort by name
    by_name = processing.sort_students(students, by="name")
    assert [s.name for s in by_name] == ["Иванов Иван", "Петров Петр", "Сидорова Анна"]
    # sort by id
    by_id = processing.sort_students(students, by="id")
    assert [s.student_id for s in by_id] == [1, 2, 3]
    # filter by min average
    filtered = processing.filter_by_min_average(students, 80.0)
    assert {s.student_id for s in filtered} == {1, 3}
    # overall average
    overall = processing.overall_average(students)
    all_grades = [g for s in students for g in s.grades]
    assert pytest.approx(overall, rel=1e-6) == sum(all_grades) / len(all_grades)
    # stats non-empty
    stats = processing.group_stats(students)
    assert stats["count"] == 3
    assert stats["best"][0] == 3
    assert stats["worst"][0] == 2
    # stats empty
    empty_stats = processing.group_stats([])
    assert empty_stats["count"] == 0
    assert empty_stats["overall_avg"] == 0.0
    assert empty_stats["best"] is None
    assert empty_stats["worst"] is None


def test_sort_students_invalid_key(sample_students):
    with pytest.raises(DataValidationError):
        processing.sort_students(sample_students, by="unknown")

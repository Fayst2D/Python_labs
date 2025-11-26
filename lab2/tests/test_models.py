import pytest
from lab2.lab.models import Student
from lab2.lab.errors import DataValidationError


def test_student_average_and_padding():
    s = Student(student_id=10, name="Test", grades=[100, 80, 90])
    assert pytest.approx(s.average, rel=1e-6) == 90.0
    # Пэддинг до 5 оценок
    row = s.to_csv_row(max_grades=5)
    assert row == ["10", "Test", "100", "80", "90", "", ""]


def test_student_average_empty():
    s = Student(student_id=1, name="NoGrades", grades=[])
    assert s.average == 0.0


def test_from_csv_row_valid():
    row = ["42", "Иванов Иван", "78", "85", "90"]
    s = Student.from_csv_row(row, line_no=1)
    assert s.student_id == 42
    assert s.name == "Иванов Иван"
    assert s.grades == [78, 85, 90]
    assert pytest.approx(s.average, rel=1e-6) == (78 + 85 + 90) / 3


@pytest.mark.parametrize("row", [
    (["", "Имя"]),                     # пустой id
    (["abc", "Имя"]),                  # нецелочисленный id
    (["1", ""]),                       # пустое имя
    (["2", "Имя", "x"]),               # нецелочисленная оценка
    (["3", "Имя", "120"]),             # вне диапазона 0..100
    (["4"]),                           # меньше 2х столбцов
])
def test_from_csv_row_invalid(row):
    with pytest.raises(DataValidationError):
        Student.from_csv_row(row, line_no=1)

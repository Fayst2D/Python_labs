import csv
import os
import pytest
from lab2.lab.models import Student
from lab2.lab import io_utils
from lab2.lab.errors import DataValidationError


def test_write_and_read_students_csv_roundtrip(tmp_path):
    students = [
        Student(1, "A", [100, 90]),
        Student(2, "B", [60]),
        Student(3, "C", []),
    ]
    path = tmp_path / "out" / "students.csv"
    abs_path, count = io_utils.write_students_csv(str(path), students)
    assert os.path.exists(abs_path)
    assert count == 3
    # Проверим содержимое: хедер с максимальным числом оценок = 2
    with open(abs_path, "r", encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    assert rows[0] == ["id", "name", "grade1", "grade2"]
    assert rows[1] == ["1", "A", "100", "90"]
    assert rows[2] == ["2", "B", "60", ""]
    assert rows[3] == ["3", "C", "", ""]
    # Прочитаем обратно
    loaded = io_utils.read_students_csv(abs_path)
    assert len(loaded) == 3
    assert loaded[0].name == "A" and loaded[0].grades == [100, 90]


def test_read_students_csv_with_and_without_header(tmp_path):
    # С хедером
    p1 = tmp_path / "with_header.csv"
    p1.write_text("id,name,grade1\n1,Имя,80\n", encoding="utf-8")
    loaded1 = io_utils.read_students_csv(str(p1))
    assert len(loaded1) == 1 and loaded1[0].student_id == 1
    # Без хедера
    p2 = tmp_path / "no_header.csv"
    p2.write_text("2,Имя2,90\n3,Имя3,\n", encoding="utf-8")
    loaded2 = io_utils.read_students_csv(str(p2))
    assert [s.student_id for s in loaded2] == [2, 3]


def test_read_students_csv_invalid_row_raises(tmp_path):
    p = tmp_path / "bad.csv"
    # Нецелочисленная оценка
    p.write_text("id,name,grade1\n1,Имя,x\n", encoding="utf-8")
    with pytest.raises(DataValidationError):
        io_utils.read_students_csv(str(p))


def test_write_top_students_csv(tmp_path):
    students = [
        Student(1, "Ivan", [90, 100]),   # avg 95
        Student(2, "Petr", [60, 80]),    # avg 70
        Student(3, "Anna", [100, 90, 80])# avg 90
    ]
    path = tmp_path / "top.csv"
    abs_path, count = io_utils.write_top_students_csv(str(path), students, top_n=2)
    assert os.path.exists(abs_path)
    assert count == 2
    # Проверим порядок и формат
    with open(abs_path, "r", encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    assert rows[0] == ["id", "name", "average", "grades"]
    # Должны быть 1-й: Ivan (95.00), 2-й: Anna (90.00)
    assert rows[1][0:3] == ["1", "Ivan", "95.00"]
    assert rows[2][0:3] == ["3", "Anna", "90.00"]
    # Колонка grades — строка с числами через пробел
    assert rows[1][3] == "90 100"

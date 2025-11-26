import pytest
from lab2.lab.models import Student


@pytest.fixture
def sample_students() -> list[Student]:
    # Разные средние для сортировки/фильтрации
    return [
        Student(student_id=1, name="Иванов Иван", grades=[80, 90]),      # ср. 85.0
        Student(student_id=2, name="Петров Петр", grades=[60, 70, 80]),  # ср. 70.0
        Student(student_id=3, name="Сидорова Анна", grades=[95, 85, 90]) # ср. 90.0
    ]

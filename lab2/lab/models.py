from dataclasses import dataclass, field
from typing import List
from .errors import DataValidationError


@dataclass
class Student:
    student_id: int
    name: str
    grades: List[int] = field(default_factory=list)

    @property
    def average(self) -> float:
        if not self.grades:
            return 0.0
        return sum(self.grades) / len(self.grades)

    def to_csv_row(self, max_grades: int) -> list:
        """Подготовить строку для записи в CSV с выравниванием по max_grades."""
        row = [str(self.student_id), self.name]
        # Заполняем оценки и добиваем пустыми ячейками до max_grades
        row.extend(str(g) for g in self.grades)
        row.extend("" for _ in range(max_grades - len(self.grades)))
        return row

    @staticmethod
    def from_csv_row(row: list, line_no: int) -> "Student":
        """
        row: [id, name, grade1, grade2, ...]
        Проверяем корректность типов и валидность оценок (0..100).
        """
        if len(row) < 2:
            raise DataValidationError(
                f"Строка {line_no}: минимум 2 колонки (id, name) требуются, получено: {len(row)}"
            )
        sid_raw, name = row[0].strip(), row[1].strip()
        if not sid_raw:
            raise DataValidationError(f"Строка {line_no}: пустой student_id")
        try:
            student_id = int(sid_raw)
        except ValueError:
            raise DataValidationError(f"Строка {line_no}: student_id должен быть целым числом, получено: {sid_raw}")

        if not name:
            raise DataValidationError(f"Строка {line_no}: пустое имя студента")

        grades: List[int] = []
        for idx, g_raw in enumerate(row[2:], start=1):
            g_raw = g_raw.strip()
            if g_raw == "":
                continue
            try:
                g = int(g_raw)
            except ValueError:
                raise DataValidationError(
                    f"Строка {line_no}: оценка grade{idx} должна быть целым числом, получено: {g_raw}"
                )
            if not (0 <= g <= 100):
                raise DataValidationError(
                    f"Строка {line_no}: оценка grade{idx} вне диапазона 0..100, получено: {g}"
                )
            grades.append(g)

        return Student(student_id=student_id, name=name, grades=grades)

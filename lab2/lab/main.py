import sys
from typing import List
from lab2.lab.models import Student
from lab2.lab import processing, io_utils
from lab2.lab.errors import LabError, DataValidationError, NotFoundError


def print_menu() -> None:
    print("\nМеню:")
    print("1) Загрузить студентов из CSV")
    print("2) Сохранить текущий список в CSV")
    print("3) Показать всех студентов")
    print("4) Добавить студента")
    print("5) Удалить студента по id")
    print("6) Обновить оценки студента по id")
    print("7) Показать статистику группы")
    print("8) Экспортировать ТОП-N студентов в CSV")
    print("9) Отсортировать студентов (avg|name|id) и показать")
    print("0) Выход")


def input_int(prompt: str) -> int:
    while True:
        raw = input(prompt).strip()
        try:
            return int(raw)
        except ValueError:
            print("Введите целое число.")


def input_non_empty(prompt: str) -> str:
    while True:
        raw = input(prompt).strip()
        if raw:
            return raw
        print("Поле не может быть пустым.")


def show_students(students: List[Student]) -> None:
    if not students:
        print("Список пуст.")
        return
    print("\nТекущие студенты:")
    for s in students:
        print(f"- id={s.student_id} | {s.name} | оценки: {s.grades} | ср.: {s.average:.2f}")


def action_load(students: List[Student]) -> List[Student]:
    path = input_non_empty("Путь к CSV (например, data/students.csv): ")
    try:
        loaded = io_utils.read_students_csv(path)
        print(f"Загружено студентов: {len(loaded)}")
        return loaded
    except FileNotFoundError:
        print(f"Файл не найден: {path}")
    except PermissionError:
        print(f"Нет прав на чтение: {path}")
    except LabError as e:
        print(f"Ошибка чтения: {e}")
    return students


def action_save(students: List[Student]) -> None:
    if not students:
        print("Нет данных для сохранения.")
        return
    path = input_non_empty("Куда сохранить CSV (например, data/out.csv): ")
    try:
        abs_path, count = io_utils.write_students_csv(path, students)
        print(f"Сохранено {count} записей в: {abs_path}")
    except PermissionError:
        print(f"Нет прав на запись: {path}")
    except LabError as e:
        print(f"Ошибка записи: {e}")


def action_add(students: List[Student]) -> None:
    try:
        sid = input_int("id студента (целое число): ")
        name = input_non_empty("ФИО: ")
        raw_grades = input("Оценки через запятую (например: 78,85,90) или пусто: ")
        grades = processing.parse_grades_input(raw_grades)
        processing.add_student(students, Student(student_id=sid, name=name, grades=grades))
        print("Студент добавлен.")
    except DataValidationError as e:
        print(f"Ошибка: {e}")


def action_remove(students: List[Student]) -> None:
    sid = input_int("id студента для удаления: ")
    try:
        processing.remove_student_by_id(students, sid)
        print("Студент удален.")
    except NotFoundError as e:
        print(e)


def action_update_grades(students: List[Student]) -> None:
    sid = input_int("id студента для обновления оценок: ")
    raw_grades = input("Новые оценки через запятую (например: 70,80,90), можно пусто: ")
    try:
        grades = processing.parse_grades_input(raw_grades)
        processing.update_student_grades(students, sid, grades)
        print("Оценки обновлены.")
    except LabError as e:
        print(f"Ошибка: {e}")


def action_stats(students: List[Student]) -> None:
    stats = processing.group_stats(students)
    print("\nСтатистика:")
    print(f"- Число студентов: {stats['count']}")
    print(f"- Средний балл по группе: {stats['overall_avg']}")
    if stats["best"]:
        bid, bname, bavg = stats["best"]
        print(f"- Лучший: id={bid}, {bname} (ср.: {bavg})")
    if stats["worst"]:
        wid, wname, wavg = stats["worst"]
        print(f"- Худший: id={wid}, {wname} (ср.: {wavg})")


def action_export_top(students: List[Student]) -> None:
    if not students:
        print("Список пуст.")
        return
    n = input_int("Сколько топ-студентов экспортировать: ")
    path = input_non_empty("Путь к CSV для экспорта (например, data/top.csv): ")
    try:
        abs_path, count = io_utils.write_top_students_csv(path, students, n)
        print(f"Экспортировано {count} записей в: {abs_path}")
    except PermissionError:
        print(f"Нет прав на запись: {path}")
    except LabError as e:
        print(f"Ошибка экспорта: {e}")


def action_sort_and_show(students: List[Student]) -> None:
    key = input_non_empty("Ключ сортировки (avg|name|id): ").strip().lower()
    try:
        sorted_list = processing.sort_students(students, by=key)
        show_students(sorted_list)
    except LabError as e:
        print(f"Ошибка: {e}")


def main() -> None:
    students: List[Student] = []
    print("Система управления студентами (CSV).")
    while True:
        print_menu()
        choice = input("Ваш выбор: ").strip()
        if choice == "1":
            students = action_load(students)
        elif choice == "2":
            action_save(students)
        elif choice == "3":
            show_students(students)
        elif choice == "4":
            action_add(students)
        elif choice == "5":
            action_remove(students)
        elif choice == "6":
            action_update_grades(students)
        elif choice == "7":
            action_stats(students)
        elif choice == "8":
            action_export_top(students)
        elif choice == "9":
            action_sort_and_show(students)
        elif choice == "0":
            print("Выход...")
            sys.exit(0)
        else:
            print("Неизвестная команда. Выберите пункт меню 0-9.")


if __name__ == "__main__":
    main()

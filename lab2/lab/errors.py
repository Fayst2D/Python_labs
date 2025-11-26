class LabError(Exception):
     """Базовое исключение для приложения."""
     pass


class DataValidationError(LabError):
     """Ошибка валидации входных данных (CSV строки, ввод пользователя и т.п.)."""
     pass


class NotFoundError(LabError):
     """Сущность не найдена."""
     pass


class FileFormatError(LabError):
     """Неверный формат файла (например, отсутствуют необходимые колонки)."""
     pass

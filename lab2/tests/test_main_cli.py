import pytest
from lab2.lab import main


def test_cli_basic_add_show_exit(monkeypatch, capsys):
    # Последовательность ввода:
    # 4 (добавить) -> id=1 -> name=Иван -> grades=90,80
    # 3 (показать)
    # 0 (выход)
    user_inputs = iter([
        "4",         # добавить
        "1",         # id
        "Иван",      # имя
        "90,80",     # оценки
        "3",         # показать всех
        "0"          # выход
    ])
    monkeypatch.setattr("builtins.input", lambda _: next(user_inputs))

    with pytest.raises(SystemExit) as ex:
        main.main()
    assert ex.value.code == 0

    out = capsys.readouterr().out
    assert "Студент добавлен." in out
    assert "id=1" in out and "Иван" in out

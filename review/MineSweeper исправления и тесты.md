# MineSweeper: исправления и тесты для ветки task/3-review-fixes

Основа: коммит 686925a ветки main. Замечания и объяснения: [ревью и разбор кода](MineSweeper%20%D1%80%D0%B5%D0%B2%D1%8C%D1%8E%20%D0%B8%20%D1%80%D0%B0%D0%B7%D0%B1%D0%BE%D1%80%20%D0%BA%D0%BE%D0%B4%D0%B0.md).

**В код игры эти правки пока не внесены.** Они проверены на временной копии (Linux, Python 3.12, pygame 2.6.1):

| Состояние | Результат pytest |
|---|---|
| Сейчас | 84 теста проходят |
| Добавлены только 4 новых теста | 4 новых падают, 84 проходят |
| Добавлены тесты и исправления | все 88 проходят |

Как читать блоки: строки с `-` удалить, строки с `+` добавить (сам знак не копировать), остальные показывают место вставки.

## Порядок работы

1. Переключитесь на ветку: `git fetch origin; git switch task/3-review-fixes`.
2. Добавьте тест, запустите `pytest` и убедитесь, что он падает.
3. Внесите исправление и снова запустите `pytest`: всё должно пройти.
4. Повторите для следующего пункта.

## 1. Открытие клетки от смайлика

Если нажать на смайлик и отпустить кнопку на клетке, клетка открывается.

### Тест

```diff
diff --git a/tests/test_game_controller.py b/tests/test_game_controller.py
index 77fa095..718a7c5 100644
--- a/tests/test_game_controller.py
+++ b/tests/test_game_controller.py
@@ -159,3 +159,11 @@ def test_both_buttons_on_closed_cell_do_not_open():
     up(controller, position, RIGHT)
     assert not controller.game.board.is_open((5, 5))
     assert not controller.game.board.is_flagged((5, 5))
+
+
+def test_drag_from_smiley_does_not_open():
+    controller = build()
+    x, y, width, height = controller.layout.smiley_rect
+    down(controller, (x + width // 2, y + height // 2), LEFT)
+    up(controller, centre(controller, (4, 4)), LEFT)
+    assert not controller.game.board.is_open((4, 4))
```

### Исправление

```diff
diff --git a/controller/game_controller.py b/controller/game_controller.py
index 61b93d4..daec7e8 100644
--- a/controller/game_controller.py
+++ b/controller/game_controller.py
@@ -91,8 +91,8 @@ class GameController:
             self._left_click(position, cell)
 
     def _left_click(self, position, cell) -> None:
-        if self._smiley_pressed and self._on_smiley(position):
-            if self.game.over:
+        if self._smiley_pressed:
+            if self._on_smiley(position) and self.game.over:
                 self.game.new_game()
         elif cell is not None:
             if not self.game.board.is_open(cell):
```

**Проверка вручную:** Нажмите на смайлик, уведите мышь на закрытую клетку и отпустите: клетка остаётся закрытой. Смайлик после конца игры по-прежнему начинает новую.

## 2. Неверная структура переводов

Файл вида `{"en": []}` роняет программу с AttributeError.

### Тест

```diff
diff --git a/tests/test_translator.py b/tests/test_translator.py
index fde3f3b..4a143f3 100644
--- a/tests/test_translator.py
+++ b/tests/test_translator.py
@@ -34,3 +34,9 @@ def test_change_language(tmp_path):
 
 def test_missing_file(tmp_path):
     assert Translator(tmp_path / "none.json").tr("start") == "start"
+
+
+def test_wrong_section_type(tmp_path):
+    path = tmp_path / "i18n.json"
+    path.write_text('{"en": []}', encoding="utf-8")
+    assert Translator(path).tr("title") == "title"
```

### Исправление

```diff
diff --git a/model/translator.py b/model/translator.py
index 8149e50..8593e76 100644
--- a/model/translator.py
+++ b/model/translator.py
@@ -11,7 +11,10 @@ class Translator:
             data = json.loads(Path(path).read_text(encoding="utf-8"))
         except (OSError, ValueError):
             data = {}
-        self.texts = data if isinstance(data, dict) else {}
+        if not isinstance(data, dict):
+            data = {}
+        self.texts = {name: section for name, section in data.items()
+                      if isinstance(section, dict)}
         self.language = language
 
     def set_language(self, language: str) -> None:
```

**Проверка вручную:** Игра запускается, надписи на всех языках на месте.

## 3. Кэш чисел клеток

Числа открытых клеток пересчитываются на каждом кадре. На поле 100×61 кэш сокращает кадр примерно с 24 до 7 мс.

### Тест

```diff
diff --git a/tests/test_board.py b/tests/test_board.py
index 1d27461..4308bdc 100644
--- a/tests/test_board.py
+++ b/tests/test_board.py
@@ -96,3 +96,10 @@ def test_chord_with_wrong_flag_explodes(board):
     board.toggle_flag((1, 0))
     board.chord((1, 1))
     assert board.exploded == (2, 0)
+
+
+def test_number_is_cached():
+    board = Board.from_mines(3, 3, [(0, 0)])
+    assert board.number((1, 1)) == 1
+    assert board.number((1, 1)) == 1
+    assert board._numbers == {(1, 1): 1}
```

### Исправление

```diff
diff --git a/model/board.py b/model/board.py
index 4bcd261..8bb4d5d 100644
--- a/model/board.py
+++ b/model/board.py
@@ -12,6 +12,7 @@ class Board:
         self.exploded = None
         self._opened = set()
         self._flagged = set()
+        self._numbers = {}  # уже посчитанные числа клеток
 
     @classmethod
     def from_mines(cls, width: int, height: int, mine_cells) -> "Board":
@@ -47,7 +48,10 @@ class Board:
                 if (c, r) != cell]
 
     def number(self, cell) -> int:
-        return sum(near in self.mine_cells for near in self.neighbours(cell))
+        if cell not in self._numbers:
+            self._numbers[cell] = sum(
+                near in self.mine_cells for near in self.neighbours(cell))
+        return self._numbers[cell]
 
     def open(self, cell) -> None:
         """Открывает клетку; пустая область раскрывается без рекурсии."""
```

**Проверка вручную:** Числа на поле те же, после новой игры числа новые (у нового поля свой кэш).

## 4. Сообщение об ошибке сохранения

Если настройки не удалось записать, пользователь об этом не узнаёт.

### Тест

```diff
diff --git a/tests/test_app.py b/tests/test_app.py
index 057b075..0a17b96 100644
--- a/tests/test_app.py
+++ b/tests/test_app.py
@@ -34,3 +34,9 @@ def test_screens(app, tmp_path):
 def test_quit_from_game(app):
     app.dispatch(key(pygame.K_RETURN))
     assert app.dispatch(pygame.event.Event(pygame.QUIT)) is False
+
+
+def test_save_error_is_reported(app, tmp_path, capsys):
+    app.store.path = tmp_path / "missing" / "config.json"
+    assert app.dispatch(pygame.event.Event(pygame.QUIT)) is False
+    assert "Не удалось сохранить настройки" in capsys.readouterr().err
```

### Исправление

```diff
diff --git a/controller/app.py b/controller/app.py
index cd8cc6d..8b82445 100644
--- a/controller/app.py
+++ b/controller/app.py
@@ -1,6 +1,7 @@
 """Приложение: запуск pygame и переключение экранов."""
 import os
 import random
+import sys
 import time
 from pathlib import Path
 
@@ -61,7 +62,7 @@ class App:
             return True
         action = self.controller.handle_event(event)
         if action == Action.QUIT:
-            self.store.save(self.settings)
+            self._save()
             return False
         if action == Action.START:
             self._open_game()
@@ -106,7 +107,7 @@ class App:
         self.screen = self._open_window(self.settings_view.SIZE)
 
     def _open_game(self) -> None:
-        self.store.save(self.settings)
+        self._save()
         settings = self.settings
         layout = BoardLayout(settings.width, settings.height,
                              self.scale.cell_size(settings),
@@ -116,6 +117,11 @@ class App:
         self._keys = set()
         self.screen = self._open_window(layout.window_size)
 
+    def _save(self) -> None:
+        if not self.store.save(self.settings):
+            print(f"Не удалось сохранить настройки: {self.store.path}",
+                  file=sys.stderr)
+
     def _open_window(self, size: tuple):
         """Создаёт окно заново, чтобы оно открывалось по центру экрана."""
         pygame.display.quit()
```

**Проверка вручную:** Настройки сохраняются как раньше. При ошибке записи в консоли появляется сообщение.

## Откат

До коммита (удалит все незакоммиченные изменения в этих папках):

```powershell
git restore controller model tests
```

После коммита с исправлениями, подставив его хеш:

```powershell
git revert <хеш>
```

## Что не входит

Задел под темы (задача #7) и объявление атрибутов `App` в `__init__`: это не ошибки. Поведение на Windows не проверялось.

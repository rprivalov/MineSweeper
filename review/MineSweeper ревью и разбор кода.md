# MineSweeper: ревью кода и разбор для новичка

Дата: 29.12.2026. Версия кода: коммит [686925a](https://github.com/rprivalov/MineSweeper/tree/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b) ветки main, VERSION = "0.1". Код игры не менялся. Исправления и тесты: [отдельный документ](MineSweeper%20%D0%B8%D1%81%D0%BF%D1%80%D0%B0%D0%B2%D0%BB%D0%B5%D0%BD%D0%B8%D1%8F%20%D0%B8%20%D1%82%D0%B5%D1%81%D1%82%D1%8B.md).

Пометки: **Факт** означает, что это видно в коде или воспроизведено запуском. **Гипотеза** означает, что на вашем окружении это не проверялось. Проверки выполнялись на Linux, Python 3.12, pygame 2.6.1.

## Содержание

1. Ревью: оценка и замечания
2. Мини-словарь ООП
3. Структура программы, классы и переменные
4. Алгоритмы и последовательность вызовов
5. Построчный разбор
6. Тесты и служебные файлы

# 1. Ревью

## Общая оценка

Код хороший для учебного и портфельного проекта: маленькие классы, понятные имена, разделение на model, view и controller соблюдено. Критичных ошибок не найдено. Есть один дефект управления, одна хрупкость при чтении переводов и один резерв по скорости.

**Факт:** все 84 теста проходят; покрытие кода программы без самих тестов около 93 %. Проверка линтера из CI проходит.

## Что сделано хорошо

- **model не зависит от pygame.** Правила игры тестируются без окна ([board.py](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/model/board.py), [game.py](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/model/game.py)).
- **Зависимости передаются снаружи.** `Game` получает генератор случайных чисел и часы параметрами, поэтому тест может подставить свои ([game.py, строка 17](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/model/game.py#L17)).
- **Нет рекурсии при раскрытии пустой области**, используется стек, поэтому большое поле не переполнит стек вызовов ([board.py, строки 60–68](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/model/board.py#L60-L68)).
- **Чтение настроек устойчиво:** нет файла, битый JSON или неверное значение не роняют игру ([settings_store.py](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/model/settings_store.py), [settings.py](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/model/settings.py#L63-L87)).
- **Состояния партии заданы перечислением** `GameState`, а не набором флагов.
- **Нет глобальных переменных**, константы лежат в атрибутах классов.

## Замечания по приоритету

| № | Важность | Замечание | Статус |
|---|---|---|---|
| 1 | Средняя | Нажали на смайлик, увели мышь на клетку и отпустили: клетка открывается | Факт |
| 2 | Низкая | Файл переводов с неверной структурой роняет программу | Факт |
| 3 | Низкая | Числа клеток пересчитываются 30 раз в секунду | Факт |
| 4 | Низкая | Ошибка сохранения настроек никак не видна | Факт |
| 5 | На будущее | Задел под темы (#7) неполный | Факт по коду |
| 6 | Учебное | Атрибуты `App` создаются вне `__init__` | Факт по коду |

### 1. Случайное открытие клетки от смайлика

Где: [game_controller.py, строки 93–101](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/controller/game_controller.py#L93-L101). Если нажатие было на смайлике, а отпускание вне его, условие `if` ложно и выполняется `elif cell is not None`, то есть клетка открывается. Игрок, который передумал нажимать смайлик и увёл мышь, может подорваться.

Замените метод `_left_click` целиком:

```python
    def _left_click(self, position, cell) -> None:
        if self._smiley_pressed:
            if self._on_smiley(position) and self.game.over:
                self.game.new_game()
        elif cell is not None:
            if not self.game.board.is_open(cell):
                self.game.open(cell)
            elif self.chord_mode == "left":
                self.game.chord(cell)
```

Тест, добавьте в конец `tests/test_game_controller.py`:

```python
def test_drag_from_smiley_does_not_open():
    controller = build()
    x, y, width, height = controller.layout.smiley_rect
    down(controller, (x + width // 2, y + height // 2), LEFT)
    up(controller, centre(controller, (4, 4)), LEFT)
    assert not controller.game.board.is_open((4, 4))
```

### 2. Неверная структура переводов

Где: [translator.py, строки 10–23](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/model/translator.py#L10-L23). Проверяется только, что весь JSON является словарём. Для `{"en": []}` вызов `tr` падает с `AttributeError: 'list' object has no attribute 'get'`.

Замените строку `self.texts = data if isinstance(data, dict) else {}` на:

```python
        if not isinstance(data, dict):
            data = {}
        self.texts = {name: section for name, section in data.items()
                      if isinstance(section, dict)}
```

Тест для `tests/test_translator.py`:

```python
def test_wrong_section_type(tmp_path):
    path = tmp_path / "i18n.json"
    path.write_text('{"en": []}', encoding="utf-8")
    assert Translator(path).tr("title") == "title"
```

### 3. Пересчёт чисел на каждом кадре

Где: [game_view.py, строки 24–27](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/view/game_view.py#L24-L27) и [board.py, строки 49–50](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/model/board.py#L49-L50). Для каждой открытой клетки каждый кадр заново перебираются соседи. Замер: самое большое поле на экране 1920×1080 (100×61), всё открыто: около 24 мс на кадр при бюджете 33 мс. С кэшем: около 7 мс. На стандартных уровнях разницы вы не заметите.

В `Board.__init__` после `self._flagged = set()` добавьте:

```python
        self._numbers = {}  # уже посчитанные числа клеток
```

Метод `number` замените на:

```python
    def number(self, cell) -> int:
        if cell not in self._numbers:
            self._numbers[cell] = sum(
                near in self.mine_cells for near in self.neighbours(cell))
        return self._numbers[cell]
```

Кэш безопасен, пока мины не меняются после первого вызова `number`. Если генератор из этапа #4 начнёт переставлять мины в уже созданном поле, кэш нужно очищать.

### 4. Молчаливая ошибка сохранения

Где: [app.py, строки 64 и 109](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/controller/app.py#L64). `SettingsStore.save` возвращает `False` при ошибке, но результат не читается. В `app.py` добавьте `import sys`, затем метод в класс `App`:

```python
    def _save(self) -> None:
        if not self.store.save(self.settings):
            print(f"Не удалось сохранить настройки: {self.store.path}",
                  file=sys.stderr)
```

Обе строки `self.store.save(self.settings)` замените на `self._save()`.

### 5. Задел под темы

- Цвета экрана настроек записаны в самом [settings_view.py](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/view/settings_view.py#L7-L11), а не в `Theme`.
- `GameView` пересоздаёт картинки клеток только при смене размера ([game_view.py, строка 19](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/view/game_view.py#L19)). Если тему можно будет менять без перезапуска, нужно проверять и смену темы.

Совет: сделать это в задаче [#7](https://github.com/rprivalov/MineSweeper/issues/7), сейчас менять не стоит.

### 6. Атрибуты вне конструктора

`App.__init__` создаёт только `title`, `store`, `translator`. Остальное появляется в `prepare`, а `_keys` только в `_open_game` ([app.py](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/controller/app.py#L27-L52)). Это работает, но новичку трудно увидеть полный список состояния объекта. Можно объявить их в `__init__` со значением `None`. Это стиль, а не ошибка.

## Проверено и не подтвердилось

- **Залипшая клавиша между экранами.** По коду казалось, что удержание Esc в игре вернёт в настройки и тут же закроет программу. Запуск с настоящим окном и удержанием клавиши это опроверг: после пересоздания окна автоповтор не возобновляется. **Гипотеза:** на Windows поведение такое же, проверьте вручную: удерживайте Esc в игре 2 секунды. Защита держится на побочном эффекте пересоздания окна, поэтому если окно перестанут пересоздавать, проверку `in_game and _is_repeat` надо пересмотреть.

## Гипотезы для ручной проверки на Windows

- При масштабе экрана 125–150 % окно может выглядеть размытым: программа не объявляет поддержку DPI.
- На двух мониторах берётся размер только первого ([app.py, строка 36](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/controller/app.py#L36)).

## Что ещё не реализовано

[RULES.md](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/docs/RULES.md) описывает 3BV, рекорды, решатель и поле без угадывания. В коде этого пока нет: это этапы [#3](https://github.com/rprivalov/MineSweeper/issues/3) и [#4](https://github.com/rprivalov/MineSweeper/issues/4). Сейчас мины ставятся случайно, поэтому и на стандартных уровнях может потребоваться угадывание. Шанс мины при первом клике: Beginner 12 %, Intermediate 16 %, Expert 21 %.

## Как внести исправления и откатить

Перейдите в ветку `task/3-review-fixes` (PowerShell):

```powershell
git fetch origin
git switch task/3-review-fixes
# вставьте исправления
pytest
git diff
```

Проверка: все тесты зелёные, `git diff` содержит только ваши правки. Откат до коммита: `git restore controller model tests`. Учтите, что эта команда удалит все незакоммиченные изменения в этих папках.

# 2. Мини-словарь ООП

| Термин | Простыми словами | Пример из проекта |
|---|---|---|
| Класс | чертёж объекта | `Board` описывает поле |
| Объект (экземпляр) | вещь, построенная по чертежу | конкретное поле 9×9 с 10 минами |
| `__init__` | конструктор, выполняется при создании объекта | `Board(9, 9, 10, rng)` |
| `self` | «этот самый объект», первый параметр метода | `self.width` |
| Атрибут | переменная внутри объекта | `board.mine_cells` |
| Метод | функция внутри класса | `board.open(cell)` |
| Атрибут класса | один на все объекты, обычно константа | `App.FPS` |
| `_имя` | внутреннее, снаружи лучше не трогать (только договорённость) | `_opened` |
| `@property` | метод, который читается как поле, без скобок | `game.over` |
| `@classmethod` | метод класса, часто «другой конструктор» | `Settings.from_dict(data)` |
| `@staticmethod` | функция внутри класса без `self` | `_clamp` |
| `Enum` | фиксированный список вариантов | `GameState.WON` |
| Композиция | объект хранит другие объекты внутри | `Game` содержит `Board` |
| Внедрение зависимости | нужный объект передают снаружи, а не создают внутри | `Game(settings, rng, clock)` |

Наследование своих классов в проекте почти не используется: наследуются только `Enum`. Всё построено на композиции.

Ещё понадобятся: **кортеж** `(столбец, строка)` задаёт клетку; **множество** `set` хранит уникальные элементы и быстро отвечает на вопрос «есть ли элемент»; **словарь** `dict` хранит пары «ключ: значение».

# 3. Структура программы

## Файлы

```text
minesweeper.py                 точка входа, VERSION
minesweeper_i18n.json          переводы на 6 языков
model/                         данные и правила, без pygame
  levels.py          Level
  settings.py        Settings
  settings_store.py  SettingsStore
  translator.py      Translator
  screen_limits.py   ScreenLimits
  display_scale.py   DisplayScale
  board.py           Board, _NoMines
  board_layout.py    BoardLayout
  game.py            GameState, Game
view/                          только рисование
  theme.py           Theme
  settings_view.py   SettingsView
  game_view.py       GameView
  cell_painter.py    CellPainter
  panel_painter.py   PanelPainter
controller/                    события и переходы
  action.py          Action
  app.py             App
  settings_controller.py  SettingsController
  game_controller.py      GameController
```

Файлы `__init__.py` пустые: они помечают папку как пакет Python, чтобы работало `from model.board import Board`.

## Идея MVC

```text
 мышь, клавиатура
        |
        v
  controller  -- меняет -->  model
        |                      ^
        | просит нарисовать    | читает
        v                      |
      view  -------------------+
        |
        v
      экран
```

Пример из жизни: model это правила шахмат и позиция, view это доска, которую вы видите, controller это рука, переставляющая фигуры.

## Кто кого создаёт

```text
App
 |- SettingsStore          читает и пишет файл настроек
 |- Translator             переводит надписи
 |- ScreenLimits           сколько помещается на экране
 |- Settings               выбор игрока (создаёт SettingsStore)
 |- SettingsView           рисует меню
 |- GameView
 |    |- Theme             цвета
 |    |- PanelPainter      счётчики и смайлик
 |    '- CellPainter       картинки клеток (создаётся при первом кадре)
 |- SettingsController     клавиши и мышь в меню
 |- DisplayScale           размер клетки
 '- на каждый запуск игры:
      BoardLayout          координаты в пикселях
      Game
       '- Board            мины, открытые клетки, флажки
      GameController       клавиши и мышь в игре
```

## Классы и их переменные

### App ([app.py](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/controller/app.py))

Главный «дирижёр».

| Переменная | Назначение |
|---|---|
| `FPS` | 30 кадров в секунду |
| `KEY_REPEAT` | автоповтор клавиш: задержка 300 мс, затем каждые 50 мс |
| `title` | заголовок окна |
| `store` | объект для файла настроек |
| `translator` | переводчик |
| `limits` | пределы экрана |
| `settings` | текущие настройки; один объект на всю программу |
| `settings_view`, `game_view` | художники двух экранов |
| `menu` | контроллер меню, живёт всё время |
| `controller` | активный контроллер: меню или игра |
| `scale` | расчёт размера клетки |
| `rng` | генератор случайных чисел |
| `screen` | поверхность окна, на ней рисуют |
| `_keys` | удерживаемые клавиши, кроме стрелок |

### Настройки

| Класс и переменная | Назначение |
|---|---|
| `Level.BEGINNER…CUSTOM` | четыре уровня |
| `Settings.CHORDS`, `LANGUAGES` | допустимые значения |
| `Settings.CELL_STEP`, `FAST_FACTOR` | шаг клетки 5, ускорение Shift в 10 раз |
| `level`, `cell_size` | уровень и размер клетки в пикселях |
| `width`, `height`, `mines` | размеры поля и число мин |
| `chord`, `language` | режим аккорда и язык |
| `SettingsStore.path` | путь к `minesweeper_config.json` |
| `Translator.texts`, `language` | все переводы и текущий язык |

### Размеры и геометрия

| Переменная | Назначение |
|---|---|
| `MIN_CELL`, `MAX_CELL` | клетка от 15 до 90 пикселей |
| `MIN_SIDE`, `MAX_SIDE` | сторона поля от 1 до 100 клеток |
| `MARGIN_WIDTH`, `MARGIN_HEIGHT`, `PANEL_HEIGHT` | запас под рамку, панель задач и игровую панель |
| `field_width`, `field_height` | сколько пикселей остаётся под поле |
| `DisplayScale.limits`, `window_width`, `window_height` | пределы и размер окна настроек |
| `columns`, `rows`, `cell_size`, `panel_height` | геометрия поля |
| `window_size` | ширина и высота игрового окна |
| `left` | отступ поля слева, чтобы оно было по центру |

### Board и Game

| Переменная | Назначение |
|---|---|
| `width`, `height` | размеры поля |
| `mine_cells` | неизменяемое множество клеток с минами |
| `exploded` | клетка взорвавшейся мины или `None` |
| `_opened`, `_flagged` | открытые клетки и клетки с флажками |
| `GameState` | READY, PLAYING, WON, LOST |
| `Game.MAX_TIME` | таймер не больше 999 |
| `settings`, `rng`, `clock` | настройки, случайность, функция времени |
| `board`, `state` | поле и состояние партии |
| `_started`, `_finished` | моменты начала и конца |

### Контроллеры

| Переменная | Назначение |
|---|---|
| `Action` | START, BACK, QUIT: что попросил контроллер |
| `SettingsController.ROWS` | порядок строк меню |
| `selected` | номер выбранной строки |
| `view`, `settings`, `limits` | художник меню, настройки, пределы |
| `GameController.LEFT, RIGHT` | номера кнопок мыши 1 и 3 |
| `ARROWS` | стрелка превращается в смещение (dx, dy) |
| `game`, `layout`, `chord_mode` | партия, геометрия, режим аккорда |
| `cursor` | выбранная клетка |
| `_held` | какие кнопки мыши сейчас зажаты |
| `_smiley_pressed` | левая кнопка нажата на смайлике |
| `_gesture`, `_gesture_done` | идёт жест двумя кнопками; аккорд по нему уже сделан |

### View

| Переменная | Назначение |
|---|---|
| `Theme.FACE`, `LIGHT`, `DARK`, `BLACK` и другие | цвета в формате (красный, зелёный, синий) |
| `SettingsView.SIZE` | окно меню 640×520 |
| `title_font`, `font`, `hint_font` | шрифты |
| `hitboxes` | прямоугольники, по которым можно щёлкать |
| `GameView.cells` | кэш картинок клеток |
| `GameView.panel` | художник панели |
| `CellPainter.closed`, `opened`, `flag`, `mine`, `exploded`, `wrong_flag`, `numbers` | готовые картинки клеток |
| `PanelPainter.SEGMENTS` | какие полоски горят у каждой цифры |

# 4. Алгоритмы и последовательность вызовов

## 4.1. Старт программы

```text
python minesweeper.py
 1. импорт controller.app тянет за собой model, view, pygame
 2. App(папка, "MineSweeper 0.1")
      SettingsStore(папка/minesweeper_config.json)   файл пока не читается
      Translator(папка/minesweeper_i18n.json)        переводы читаются сразу
 3. App.run()
      os.environ: окно по центру
      pygame.init()
      App.prepare(размер первого экрана)
          ScreenLimits(ширина, высота)
          SettingsStore.load() -> Settings
          Settings.fit_to(limits)
          Translator.set_language(...)
          SettingsView, GameView(Theme()), SettingsController
          DisplayScale, random.Random()
          _open_menu() -> _open_window((640, 520))
      App._loop()
 4. после выхода из цикла: pygame.quit()
```

## 4.2. Чтение настроек

```text
SettingsStore.load()
  прочитать файл и разобрать JSON
  ошибка (нет файла, нет прав, битый JSON) -> Settings() по умолчанию
  иначе Settings.from_dict(data):
     1. создать настройки по умолчанию
     2. data не словарь -> вернуть их
     3. применить уровень, если он известен
     4. принять cell_size, а для custom ещё width, height, mines,
        только если это целое число в допустимых границах
     5. поле меньше 2 клеток -> 9x9
     6. ограничить число мин
     7. принять chord и language из списка разрешённых
App.prepare -> Settings.fit_to(limits): custom не больше экрана
```

Идея: начинаем с заведомо правильного объекта и заменяем значения только проверенными.

Пример: в файле `{"level": "custom", "width": 500, "height": 20, "mines": "много"}`. Ширина 500 вне границ, остаётся 9. Высота 20 принята. «много» не число, остаётся 10 мин.

## 4.3. Главный цикл

```text
пока истина:
    для каждого события из pygame.event.get():
        запомнить активный контроллер
        если App.dispatch(event) вернул False: выйти
        если контроллер сменился: прервать обработку пачки
    App.draw()            нарисовать кадр в памяти
    pygame.display.flip() показать его
    clock.tick(30)        подождать до следующего кадра
```

Событие это сообщение от системы: нажали клавишу, сдвинули мышь, закрыли окно. Программа 30 раз в секунду забирает накопившиеся события и по очереди реагирует.

## 4.4. Обработка одного события

```text
App.dispatch(event)
  в игре и это повтор клавиши (кроме стрелок)? -> ничего не делать
  action = self.controller.handle_event(event)
  QUIT  -> сохранить настройки, вернуть False
  START -> _open_game()
  BACK  -> _open_menu()
  None  -> просто продолжить
```

Здесь работает **полиморфизм без наследования** («утиная типизация»): `App` не спрашивает, меню это или игра. У обоих контроллеров есть метод `handle_event`, этого достаточно.

## 4.5. Переходы между экранами

```text
             START (Enter, кнопка)
   +-------+ ----------------------> +------+
   | МЕНЮ  |                         | ИГРА |
   +-------+ <---------------------- +------+
       |          BACK (Esc)            |
       | QUIT (Esc, крестик)            | QUIT (крестик)
       v                                v
     сохранить настройки и выйти
```

## 4.6. События в меню

| Событие | Цепочка вызовов |
|---|---|
| Вверх или вниз | `handle_event` → `_handle_key` → меняется `selected` по кругу |
| Влево или вправо | `_handle_key` → `_change` → `Settings.change` |
| Щелчок по `<` или `>` | `_handle_click` → `SettingsView.hit` → `_change` |
| Enter или кнопка запуска | возврат `Action.START` |
| Esc или крестик | возврат `Action.QUIT` |

Клик работает благодаря `hitboxes`: пока `SettingsView.draw` рисует стрелки, он запоминает их прямоугольники. При щелчке ищется прямоугольник, содержащий точку.

## 4.7. Запуск игры

```text
App._open_game()
  SettingsStore.save(settings)
  DisplayScale.cell_size(settings)  -> размер клетки
  BoardLayout(...)                  -> размер окна
  Game(settings, rng, time.monotonic)
      new_game() -> Board(...) -> случайные мины; состояние READY
  GameController(game, layout, chord)
  _keys = set()
  _open_window(layout.window_size)
```

## 4.8. Размер клетки

1. Взять выбранный размер.
2. Если поле с панелью помещается в окно 640×520, увеличить клетку до заполнения, но не больше 90.
3. Ограничить тем, что помещается на экран; меньше 1 пикселя не делать.

Пример для Beginner 9×9 и клетки 30: по ширине 640 // 9 = 71, по высоте (520 − 60) // 9 = 51. Берётся меньшее: 51.

## 4.9. События в игре

| Действие игрока | Цепочка вызовов |
|---|---|
| Движение мыши | `_move_to` → `BoardLayout.cell_at` → `cursor` |
| Нажата ЛКМ | `_press`: запомнить кнопку и был ли это смайлик |
| Отпущена ЛКМ | `_release` → `_left_click` → `Game.open` или `Game.chord` |
| Нажата ПКМ | `_press` → `Game.toggle_flag` (флаг ставится по нажатию) |
| Обе кнопки в режиме both | `_press`: `_gesture = True` → первый `_release` → `Game.chord` |
| Стрелки | `_handle_key`: сдвиг `cursor` внутри поля |
| Enter | открытая клетка → `chord`, закрытая → `open` |
| Пробел | игра окончена → `new_game`, иначе `toggle_flag` |
| Esc | `Action.BACK` |

Главная цепочка открытия клетки:

```text
MOUSEBUTTONUP
 -> App.dispatch
   -> GameController.handle_event
     -> _release -> _left_click
       -> Game.open(cell)
            партия окончена или флажок? выйти
            READY -> PLAYING, засечь время
            Board.open(cell)     раскрыть
            _check_end()         победа или проигрыш?
 -> App.draw
   -> GameView.draw -> _draw_panel, _image для каждой клетки
```

## 4.10. Раскрытие пустой области (flood fill)

```text
клетка уже открыта или с флажком -> выйти
открыть клетку
это мина -> запомнить exploded, выйти
stack = [клетка]
пока stack не пуст:
    current = взять последнюю
    если число current не 0 -> соседей не трогать
    иначе для каждого соседа без флажка и ещё не открытого:
        открыть и положить в stack
```

Пример на поле 4×1, мина справа (`*`):

```text
клетки:  0 1 2 3
числа:   0 0 1 *
клик по 0: открыть 0, stack=[0]
  взяли 0 (число 0): открыть 1, stack=[1]
  взяли 1 (число 0): открыть 2, stack=[2]
  взяли 2 (число 1): соседей не трогаем
открыты 0, 1, 2 -> все безопасные -> победа
```

Каждая клетка попадает в стек не больше одного раза, поэтому время растёт пропорционально площади поля.

## 4.11. Аккорд

```text
клетка открыта и число не 0?
флажков вокруг ровно столько, сколько число?
  да -> Board.open для каждого соседа (флажки и открытые пропускаются)
```

Неверный флажок означает, что среди открываемых соседей окажется мина, и это проигрыш.

## 4.12. Конец игры

```text
Game._check_end()
  exploded не None         -> LOST
  открыты все без мин      -> WON, флажки на все мины
  иначе                    -> играем дальше
  при WON и LOST: запомнить _finished (таймер замирает)
```

Дальше `Game.over` равно `True`: `open`, `toggle_flag` и `chord` ничего не меняют. Смайлик или пробел вызывают `new_game`, и всё начинается с READY. Esc возвращает в меню.

## 4.13. Отрисовка кадра

```text
App.draw -> set_language
  меню: SettingsView.draw -> заголовок, строки (_draw_row, _value, _text, _fit), подсказка
  игра: GameView.draw
          CellPainter (один раз на размер)
          заливка фона
          _draw_panel -> draw_counter(мины), draw_counter(время), draw_smiley
          для каждой клетки: _image -> blit
          рамка курсора
```

Весь кадр рисуется заново каждый раз, поэтому таймер обновляется сам, без отдельного события.

# 5. Построчный разбор

Номер слева совпадает с номером строки в файле. Пустые строки только разделяют блоки и не поясняются.


## 5.1. minesweeper.py: точка входа

[Открыть на GitHub](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/minesweeper.py)


```python
  1  """MineSweeper на pygame: точка входа."""
  2  from pathlib import Path
  3
  4  from controller.app import App
  5
  6  VERSION = "0.1"
  7
  8
  9  if __name__ == "__main__":
 10      App(Path(__file__).resolve().parent, f"MineSweeper {VERSION}").run()
```

- **1**: Строка документации модуля: кратко говорит, что в файле. Действий не выполняет.
- **2**: Берём класс `Path` для удобной работы с путями к файлам.
- **4**: Импортируем класс приложения `App` из пакета controller.
- **6**: Константа версии. Нужна для заголовка окна и тегов Git.
- **9**: Условие истинно, только когда файл запустили напрямую, а не импортировали (например, из теста).
- **10**: Находим папку скрипта (`resolve` даёт полный путь, `parent` папку), создаём объект `App` с папкой и заголовком и вызываем `run`. Так файл настроек ищется рядом с программой, откуда бы её ни запустили.

## 5.2. controller/action.py: действия контроллеров

[Открыть на GitHub](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/controller/action.py)


```python
  1  """Действия, которые контроллеры передают приложению."""
  2  from enum import Enum
  3
  4
  5  class Action(Enum):
  6      START = "start"
  7      BACK = "back"
  8      QUIT = "quit"
```

- **1**: Описание модуля.
- **2**: Импорт базового класса перечислений.
- **5**: Класс `Action` наследует `Enum`: набор фиксированных значений. Защищает от опечаток в строках.
- **6**: Начать игру.
- **7**: Вернуться в настройки.
- **8**: Выйти из программы.

## 5.3. controller/app.py: приложение

[Открыть на GitHub](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/controller/app.py)

### Импорты


```python
  1  """Приложение: запуск pygame и переключение экранов."""
  2  import os
  3  import random
  4  import time
  5  from pathlib import Path
  6
  7  import pygame
  8
  9  from controller.action import Action
 10  from controller.game_controller import GameController
 11  from controller.settings_controller import SettingsController
 12  from model.board_layout import BoardLayout
 13  from model.display_scale import DisplayScale
 14  from model.game import Game
 15  from model.screen_limits import ScreenLimits
 16  from model.settings_store import SettingsStore
 17  from model.translator import Translator
 18  from view.game_view import GameView
 19  from view.settings_view import SettingsView
 20  from view.theme import Theme
```

- **1**: Описание модуля.
- **2**: `os` нужен для переменной окружения SDL (библиотеки под pygame).
- **3**: `random` даёт генератор случайных чисел для мин.
- **4**: `time` даёт часы для таймера.
- **5**: `Path` для типа параметра `base_dir`.
- **7**: Библиотека игр: окно, события, рисование.
- **9**: Действия от контроллеров.
- **10**: Контроллер игры.
- **11**: Контроллер меню.
- **12**: Геометрия игрового окна.
- **13**: Расчёт размера клетки.
- **14**: Партия.
- **15**: Пределы экрана.
- **16**: Файл настроек.
- **17**: Переводы.
- **18**: Отрисовка игры.
- **19**: Отрисовка меню.
- **20**: Цвета.

### Создание и запуск


```python
 23  class App:
 24      FPS = 30
 25      KEY_REPEAT = (300, 50)
 26
 27      def __init__(self, base_dir: Path, title: str):
 28          self.title = title
 29          self.store = SettingsStore(base_dir / "minesweeper_config.json")
 30          self.translator = Translator(base_dir / "minesweeper_i18n.json")
 31
 32      def run(self) -> None:
 33          os.environ.setdefault("SDL_VIDEO_CENTERED", "1")
 34          pygame.init()
 35          try:
 36              self.prepare(pygame.display.get_desktop_sizes()[0])
 37              self._loop()
 38          finally:
 39              pygame.quit()
```

- **23**: Объявление класса приложения.
- **24**: Атрибут класса: частота кадров.
- **25**: Кортеж (задержка, интервал) автоповтора клавиш в мс.
- **27**: Конструктор: папка программы и заголовок окна.
- **28**: Запоминаем заголовок.
- **29**: Создаём хранилище настроек. Оператор `/` у `Path` склеивает путь.
- **30**: Создаём переводчик, он сразу читает JSON.
- **32**: Метод запуска. `-> None` подсказывает, что он ничего не возвращает.
- **33**: Просим SDL центрировать окно; `setdefault` не перетирает значение, заданное пользователем.
- **34**: Инициализация всех модулей pygame.
- **35**: Начало блока с гарантированной уборкой.
- **36**: Берём размер первого экрана (`[0]`) и готовим объекты.
- **37**: Бесконечный цикл игры; возврат из него означает выход.
- **38**: `finally` выполнится даже при ошибке.
- **39**: Закрываем pygame и окно.

### Подготовка объектов


```python
 41      def prepare(self, screen_size: tuple) -> None:
 42          """Создаёт объекты и открывает экран настроек."""
 43          self.limits = ScreenLimits(*screen_size)
 44          self.settings = self.store.load()
 45          self.settings.fit_to(self.limits)
 46          self.translator.set_language(self.settings.language)
 47          self.settings_view = SettingsView(self.translator)
 48          self.game_view = GameView(Theme())
 49          self.menu = SettingsController(self.settings, self.limits, self.settings_view)
 50          self.scale = DisplayScale(self.limits, self.settings_view.SIZE)
 51          self.rng = random.Random()
 52          self._open_menu()
```

- **41**: Отдельный метод, чтобы тесты могли подготовить приложение без бесконечного цикла.
- **42**: Описание метода.
- **43**: `*screen_size` распаковывает кортеж в два аргумента: ширину и высоту.
- **44**: Читаем настройки из файла или берём стандартные.
- **45**: Урезаем слишком большое поле Custom.
- **46**: Включаем сохранённый язык.
- **47**: Художник меню; получает переводчик.
- **48**: Художник игры; получает новую тему.
- **49**: Контроллер меню работает с тем же объектом настроек, поэтому изменения видят все.
- **50**: Расчёт масштаба: пределы экрана и размер окна меню.
- **51**: Генератор случайных чисел, один на всю программу.
- **52**: Показываем меню; здесь же появляются `controller` и `screen`.

### Обработка событий


```python
 54      @property
 55      def in_game(self) -> bool:
 56          return self.controller is not self.menu
 57
 58      def dispatch(self, event) -> bool:
 59          """Обрабатывает событие; False означает выход из программы."""
 60          if self.in_game and self._is_repeat(event):
 61              return True
 62          action = self.controller.handle_event(event)
 63          if action == Action.QUIT:
 64              self.store.save(self.settings)
 65              return False
 66          if action == Action.START:
 67              self._open_game()
 68          elif action == Action.BACK:
 69              self._open_menu()
 70          return True
```

- **54**: Декоратор: метод ниже читается как поле.
- **55**: `in_game` отвечает, идёт ли игра.
- **56**: Если активный контроллер не меню, значит игра. `is not` сравнивает, тот же ли это объект.
- **58**: Метод получает одно событие и возвращает, продолжать ли работу.
- **59**: Описание.
- **60**: В игре отсеиваем повторы клавиш, кроме стрелок.
- **61**: Повтор: ничего не делаем, но программа работает.
- **62**: Отдаём событие активному контроллеру и получаем действие.
- **63**: Игрок хочет выйти?
- **64**: Сохраняем настройки.
- **65**: `False` остановит цикл.
- **66**: Нажат старт?
- **67**: Открываем игру.
- **68**: Иначе, нажат возврат?
- **69**: Открываем меню.
- **70**: Продолжаем работу.

### Рисование и главный цикл


```python
 72      def draw(self) -> None:
 73          self.translator.set_language(self.settings.language)
 74          if self.in_game:
 75              self.game_view.draw(self.screen, self.controller.game,
 76                                  self.controller.layout, self.controller.cursor)
 77          else:
 78              self.settings_view.draw(self.screen, self.settings, self.menu.ROWS,
 79                                      self.menu.selected)
 80
 81      def _loop(self) -> None:
 82          clock = pygame.time.Clock()
 83          while True:
 84              for event in pygame.event.get():
 85                  controller = self.controller
 86                  if not self.dispatch(event):
 87                      return
 88                  if self.controller is not controller:
 89                      break  # остальные события относились к старому окну
 90              self.draw()
 91              pygame.display.flip()
 92              clock.tick(self.FPS)
```

- **72**: Метод рисует текущий экран.
- **73**: Язык мог измениться в меню, обновляем перед рисованием.
- **74**: Если идёт игра,
- **75**: вызываем художника игры: поверхность, партия,
- **76**: геометрия и положение курсора.
- **77**: Иначе это меню.
- **78**: Художник меню получает поверхность, настройки, список строк
- **79**: и номер выбранной строки.
- **81**: Главный цикл; `_` в начале имени значит «внутренний».
- **82**: Объект, ограничивающий частоту кадров.
- **83**: Бесконечный цикл.
- **84**: Забираем все накопившиеся события и перебираем их.
- **85**: Запоминаем контроллер до обработки.
- **86**: Обрабатываем событие; `False` значит выход.
- **87**: `return` завершает цикл.
- **88**: Сменился ли экран?
- **89**: `break` прерывает перебор: старые события не должны попасть в новое окно.
- **90**: Рисуем кадр в памяти.
- **91**: Показываем готовый кадр на экране.
- **92**: Пауза, чтобы было не больше 30 кадров в секунду и процессор не грелся.

### Повторы клавиш и меню


```python
 94      def _is_repeat(self, event) -> bool:
 95          """Повторяются только стрелки: Enter и пробел действуют один раз."""
 96          if event.type == pygame.KEYUP:
 97              self._keys.discard(event.key)
 98          elif event.type == pygame.KEYDOWN and event.key not in GameController.ARROWS:
 99              if event.key in self._keys:
100                  return True
101              self._keys.add(event.key)
102          return False
103
104      def _open_menu(self) -> None:
105          self.controller = self.menu
106          self.screen = self._open_window(self.settings_view.SIZE)
```

- **94**: Метод отвечает, является ли событие повтором.
- **95**: Описание.
- **96**: Клавишу отпустили?
- **97**: Убираем её из удерживаемых; `discard` не падает, если её там нет.
- **98**: Нажата клавиша, и это не стрелка?
- **99**: Она уже числится нажатой?
- **100**: Значит это повтор.
- **101**: Первое нажатие: запоминаем.
- **102**: Не повтор.
- **104**: Переход в меню.
- **105**: Активным становится контроллер меню.
- **106**: Открываем окно 640×520.

### Переход в игру и окно


```python
108      def _open_game(self) -> None:
109          self.store.save(self.settings)
110          settings = self.settings
111          layout = BoardLayout(settings.width, settings.height,
112                               self.scale.cell_size(settings),
113                               self.limits.PANEL_HEIGHT, GameView.MIN_WIDTH)
114          game = Game(settings, self.rng, time.monotonic)
115          self.controller = GameController(game, layout, settings.chord)
116          self._keys = set()
117          self.screen = self._open_window(layout.window_size)
118
119      def _open_window(self, size: tuple):
120          """Создаёт окно заново, чтобы оно открывалось по центру экрана."""
121          pygame.display.quit()
122          pygame.display.init()
123          screen = pygame.display.set_mode(size)
124          pygame.display.set_caption(self.title)
125          pygame.key.set_repeat(*self.KEY_REPEAT)
126          return screen
```

- **108**: Переход в игру.
- **109**: Сохраняем выбранные настройки.
- **110**: Короткое имя для удобства.
- **111**: Создаём геометрию: ширина и высота в клетках,
- **112**: размер клетки от `DisplayScale`,
- **113**: высота панели и минимальная ширина окна.
- **114**: Новая партия. `time.monotonic` передаётся без скобок: это сама функция, `Game` вызовет её позже. Эти часы не прыгают при переводе системного времени.
- **115**: Контроллер игры становится активным.
- **116**: Пустое множество удерживаемых клавиш.
- **117**: Окно под размер поля.
- **119**: Метод создания окна.
- **120**: Описание.
- **121**: Закрываем подсистему окна.
- **122**: Запускаем заново, чтобы новое окно встало по центру.
- **123**: Создаём окно и получаем поверхность для рисования.
- **124**: Заголовок окна.
- **125**: Включаем автоповтор; `*` распаковывает кортеж. Настройка сбрасывается вместе с окном, поэтому задаётся здесь.
- **126**: Возвращаем поверхность.

## 5.4. controller/game_controller.py: управление игрой

[Открыть на GitHub](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/controller/game_controller.py)

### Начало и конструктор


```python
  1  """Управление игрой мышью и клавиатурой."""
  2  import pygame
  3
  4  from controller.action import Action
  5
  6
  7  class GameController:
  8      LEFT, RIGHT = 1, 3
  9      ARROWS = {
 10          pygame.K_LEFT: (-1, 0), pygame.K_RIGHT: (1, 0),
 11          pygame.K_UP: (0, -1), pygame.K_DOWN: (0, 1),
 12      }
 13
 14      def __init__(self, game, layout, chord_mode: str):
 15          self.game = game
 16          self.layout = layout
 17          self.chord_mode = chord_mode  # "left" или "both"
 18          self.cursor = (0, 0)
 19          self._held = set()
 20          self._smiley_pressed = False
 21          self._gesture = self._gesture_done = False
```

- **1**: Описание модуля.
- **2**: pygame нужен для кодов клавиш и событий.
- **4**: Действия для приложения.
- **7**: Класс управления игрой.
- **8**: Множественное присваивание: номера левой и правой кнопок.
- **9**: Словарь «клавиша → смещение».
- **10**: Влево: столбец −1; вправо: +1.
- **11**: Вверх: строка −1; вниз: +1. Ось Y на экране направлена вниз.
- **12**: Конец словаря.
- **14**: Конструктор получает партию, геометрию и режим аккорда.
- **15**: Запоминаем партию.
- **16**: Запоминаем геометрию.
- **17**: `left` или `both`.
- **18**: Курсор в левой верхней клетке.
- **19**: Пустое множество зажатых кнопок мыши.
- **20**: Нажатия на смайлике пока не было.
- **21**: Оба признака жеста равны `False` (цепочное присваивание).

### Разбор события


```python
 23      def handle_event(self, event):
 24          """Возвращает Action или None."""
 25          if event.type == pygame.QUIT:
 26              return Action.QUIT
 27          if event.type == pygame.KEYDOWN:
 28              return self._handle_key(event.key)
 29          if event.type == pygame.MOUSEMOTION:
 30              self._move_to(event.pos)
 31          elif event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
 32              if event.button in (self.LEFT, self.RIGHT):
 33                  if event.type == pygame.MOUSEBUTTONDOWN:
 34                      self._press(event.pos, event.button)
 35                  else:
 36                      self._release(event.pos, event.button)
 37          return None
```

- **23**: Главный метод, его вызывает `App`.
- **24**: Описание.
- **25**: Закрытие окна?
- **26**: Просим выйти.
- **27**: Нажата клавиша?
- **28**: Передаём код клавиши дальше и возвращаем результат.
- **29**: Движение мыши?
- **30**: Двигаем курсор.
- **31**: Нажатие или отпускание кнопки?
- **32**: Интересуют только левая и правая (колесо пропускаем).
- **33**: Нажатие?
- **34**: Обрабатываем нажатие.
- **35**: Иначе это отпускание.
- **36**: Обрабатываем отпускание.
- **37**: Приложению делать нечего.

### Клавиатура и курсор


```python
 39      def _handle_key(self, key):
 40          if key == pygame.K_ESCAPE:
 41              return Action.BACK
 42          if key in self.ARROWS:
 43              step_x, step_y = self.ARROWS[key]
 44              board = self.game.board
 45              column, row = self.cursor
 46              self.cursor = (max(0, min(column + step_x, board.width - 1)),
 47                             max(0, min(row + step_y, board.height - 1)))
 48          elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):
 49              if self.game.board.is_open(self.cursor):
 50                  self.game.chord(self.cursor)
 51              else:
 52                  self.game.open(self.cursor)
 53          elif key == pygame.K_SPACE:
 54              if self.game.over:
 55                  self.game.new_game()
 56              else:
 57                  self.game.toggle_flag(self.cursor)
 58          return None
 59
 60      def _move_to(self, position):
 61          cell = self.layout.cell_at(position)
 62          if cell is not None:
 63              self.cursor = cell
 64          return cell
 65
 66      def _on_smiley(self, position) -> bool:
 67          return pygame.Rect(self.layout.smiley_rect).collidepoint(position)
```

- **39**: Обработка клавиши.
- **40**: Esc?
- **41**: Вернуться в настройки.
- **42**: Это стрелка (есть такой ключ в словаре)?
- **43**: Распаковываем смещение.
- **44**: Поле нужно ради его границ.
- **45**: Распаковываем курсор.
- **46**: `max(0, min(..))` не даёт выйти за левый и правый край.
- **47**: То же по вертикали.
- **48**: Enter основной или на цифровом блоке?
- **49**: Клетка уже открыта?
- **50**: Тогда аккорд.
- **51**: Иначе
- **52**: открываем.
- **53**: Пробел?
- **54**: Партия окончена?
- **55**: Новая партия.
- **56**: Иначе
- **57**: ставим или снимаем флаг.
- **58**: Для этих клавиш приложению действий не нужно.
- **60**: Перемещение курсора по координатам мыши.
- **61**: Переводим пиксели в клетку.
- **62**: Мышь над полем?
- **63**: Ставим курсор.
- **64**: Возвращаем клетку или `None`.
- **66**: Находится ли точка на смайлике.
- **67**: `pygame.Rect` строит прямоугольник, `collidepoint` проверяет попадание.

### Кнопки мыши


```python
 69      def _press(self, position, button: int) -> None:
 70          self._held.add(button)
 71          cell = self._move_to(position)
 72          if button == self.LEFT:
 73              self._smiley_pressed = self._on_smiley(position)
 74          if self.chord_mode == "both" and len(self._held) == 2:
 75              self._gesture = True
 76          elif button == self.RIGHT and cell is not None:
 77              self.game.toggle_flag(cell)
 78
 79      def _release(self, position, button: int) -> None:
 80          if button not in self._held:  # нажатие было в другом окне
 81              return
 82          self._held.discard(button)
 83          cell = self._move_to(position)
 84          if self._gesture:
 85              if not self._gesture_done and cell is not None:
 86                  self.game.chord(cell)
 87              self._gesture_done = True
 88              if not self._held:
 89                  self._gesture = self._gesture_done = False
 90          elif button == self.LEFT:
 91              self._left_click(position, cell)
 92
 93      def _left_click(self, position, cell) -> None:
 94          if self._smiley_pressed and self._on_smiley(position):
 95              if self.game.over:
 96                  self.game.new_game()
 97          elif cell is not None:
 98              if not self.game.board.is_open(cell):
 99                  self.game.open(cell)
100              elif self.chord_mode == "left":
101                  self.game.chord(cell)
```

- **69**: Нажата кнопка.
- **70**: Запоминаем, что она зажата.
- **71**: Двигаем курсор и получаем клетку.
- **72**: Если это левая,
- **73**: запоминаем, нажата ли она на смайлике.
- **74**: Режим двух кнопок и зажаты обе?
- **75**: Начался жест аккорда.
- **76**: Иначе правая кнопка над клеткой
- **77**: ставит или снимает флаг.
- **79**: Кнопка отпущена.
- **80**: Мы не видели её нажатия (например, нажали в старом окне)?
- **81**: Игнорируем.
- **82**: Убираем из зажатых.
- **83**: Обновляем курсор.
- **84**: Идёт жест двумя кнопками?
- **85**: Аккорд ещё не делали и мышь над клеткой?
- **86**: Делаем аккорд.
- **87**: Отмечаем, чтобы вторая кнопка не повторила его.
- **88**: Отпущены обе?
- **89**: Жест закончен, сбрасываем признаки.
- **90**: Обычное отпускание левой:
- **91**: обрабатываем клик.
- **93**: Обработка левого клика.
- **94**: Нажали и отпустили на смайлике?
- **95**: Партия окончена?
- **96**: Начинаем новую.
- **97**: Иначе, если мышь над клеткой (сюда же попадает дефект из замечания 1),
- **98**: и клетка закрыта,
- **99**: открываем.
- **100**: Открытая клетка в режиме `left`:
- **101**: делаем аккорд.

## 5.5. controller/settings_controller.py: управление меню

[Открыть на GitHub](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/controller/settings_controller.py)

### Начало и конструктор


```python
  1  """Управление экраном настроек."""
  2  import pygame
  3
  4  from controller.action import Action
  5
  6
  7  class SettingsController:
  8      ROWS = ("level", "cell_size", "width", "height", "mines", "chord",
  9              "language", "start")
 10      START = Action.START
 11      QUIT = Action.QUIT
 12
 13      def __init__(self, settings, limits, view=None):
 14          self.settings = settings
 15          self.limits = limits
 16          self.view = view
 17          self.selected = 0
```

- **1**: Описание.
- **2**: pygame для событий и клавиш.
- **4**: Действия.
- **7**: Класс управления меню.
- **8**: Кортеж строк меню по порядку.
- **9**: Продолжение кортежа: язык и кнопка старта.
- **10**: Короткое имя для `Action.START`.
- **11**: Короткое имя для `Action.QUIT`.
- **13**: Конструктор. `view=None` позволяет тестировать без художника.
- **14**: Настройки, которые будем менять.
- **15**: Пределы экрана.
- **16**: Художник нужен, чтобы понять, куда щёлкнули.
- **17**: Выбрана первая строка.

### События и клавиши


```python
 19      def handle_event(self, event):
 20          """Возвращает START, QUIT или None."""
 21          if event.type == pygame.QUIT:
 22              return self.QUIT
 23          if event.type == pygame.KEYDOWN:
 24              return self._handle_key(event)
 25          if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
 26              return self._handle_click(event.pos)
 27          return None
 28
 29      def _handle_key(self, event):
 30          if event.key == pygame.K_ESCAPE:
 31              return self.QUIT
 32          if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
 33              return self.START
 34          if event.key == pygame.K_SPACE and self.ROWS[self.selected] == "start":
 35              return self.START
 36          if event.key in (pygame.K_UP, pygame.K_DOWN):
 37              step = 1 if event.key == pygame.K_DOWN else -1
 38              self.selected = (self.selected + step) % len(self.ROWS)
 39          elif event.key in (pygame.K_LEFT, pygame.K_RIGHT):
 40              self._change(1 if event.key == pygame.K_RIGHT else -1,
 41                           bool(event.mod & pygame.KMOD_SHIFT))
 42          return None
```

- **19**: Главный метод.
- **20**: Описание.
- **21**: Закрыли окно?
- **22**: Выход.
- **23**: Клавиша?
- **24**: Передаём всё событие: нужен ещё Shift.
- **25**: Щелчок левой кнопкой (1)?
- **26**: Обрабатываем по координатам.
- **27**: Остальное игнорируем.
- **29**: Обработка клавиши.
- **30**: Esc?
- **31**: Выход.
- **32**: Enter?
- **33**: Старт.
- **34**: Пробел на строке «start»?
- **35**: Старт.
- **36**: Вверх или вниз?
- **37**: Вниз это +1, вверх −1 (условие в одну строку).
- **38**: `%` (остаток от деления) делает список круговым.
- **39**: Влево или вправо?
- **40**: Направление +1 или −1,
- **41**: и признак Shift: `&` проверяет нужный бит в `mod`.
- **42**: Действия для приложения нет.

### Мышь и изменение значения


```python
 44      def _handle_click(self, position):
 45          hit = self.view.hit(position) if self.view else None
 46          if hit is None:
 47              return None
 48          self.selected, direction = hit
 49          if self.ROWS[self.selected] == "start":
 50              return self.START
 51          self._change(direction, bool(pygame.key.get_mods() & pygame.KMOD_SHIFT))
 52          return None
 53
 54      def _change(self, direction: int, fast: bool) -> None:
 55          name = self.ROWS[self.selected]
 56          if name != "start":
 57              self.settings.change(name, direction, self.limits, fast)
```

- **44**: Обработка щелчка.
- **45**: Спрашиваем у художника, по какому элементу попали.
- **46**: Мимо?
- **47**: Ничего не делаем.
- **48**: Распаковываем строку и направление.
- **49**: Это кнопка запуска?
- **50**: Старт.
- **51**: Меняем значение; Shift читаем у клавиатуры, так как в событии мыши его нет.
- **52**: Действия нет.
- **54**: Общий метод изменения.
- **55**: Имя выбранной строки.
- **56**: Кнопку «start» менять нечего.
- **57**: Изменение делает сама модель `Settings`.

## 5.6. model/levels.py: уровни

[Открыть на GitHub](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/model/levels.py)


```python
  1  """Уровни сложности."""
  2  from enum import Enum
  3
  4
  5  class Level(Enum):
  6      BEGINNER = "beginner"
  7      INTERMEDIATE = "intermediate"
  8      EXPERT = "expert"
  9      CUSTOM = "custom"
 10
 11      @property
 12      def preset(self) -> tuple:
 13          """Ширина, высота и число мин уровня."""
 14          return {
 15              Level.BEGINNER: (9, 9, 10),
 16              Level.INTERMEDIATE: (16, 16, 40),
 17              Level.EXPERT: (30, 16, 99),
 18              Level.CUSTOM: (9, 9, 10),
 19          }[self]
```

- **1**: Описание.
- **2**: Импорт `Enum`.
- **5**: Перечисление уровней.
- **6**: Новичок. Строка справа попадает в файл и в ключи переводов.
- **7**: Любитель.
- **8**: Эксперт.
- **9**: Свой.
- **11**: Свойство: читается как `level.preset`.
- **12**: Возвращает кортеж.
- **13**: Описание: ширина, высота, мины.
- **14**: Начинаем словарь и сразу выбираем из него.
- **15**: 9×9, 10 мин.
- **16**: 16×16, 40 мин.
- **17**: 30×16, 99 мин.
- **18**: Для Custom это стартовые значения.
- **19**: `[self]` берёт запись для текущего уровня.

## 5.7. model/screen_limits.py: пределы экрана

[Открыть на GitHub](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/model/screen_limits.py)


```python
  1  """Пределы размеров поля для экрана."""
  2
  3
  4  class ScreenLimits:
  5      MIN_CELL, MAX_CELL = 15, 90
  6      MIN_SIDE, MAX_SIDE = 1, 100
  7      MARGIN_WIDTH = 20
  8      MARGIN_HEIGHT = 100  # заголовок окна и панель задач
  9      PANEL_HEIGHT = 60
 10
 11      def __init__(self, screen_width: int, screen_height: int):
 12          self.field_width = screen_width - self.MARGIN_WIDTH
 13          self.field_height = screen_height - self.MARGIN_HEIGHT - self.PANEL_HEIGHT
 14
 15      def max_width(self, cell_size: int) -> int:
 16          return self._clamp(self.field_width // cell_size, self.MIN_SIDE, self.MAX_SIDE)
 17
 18      def max_height(self, cell_size: int) -> int:
 19          return self._clamp(self.field_height // cell_size, self.MIN_SIDE, self.MAX_SIDE)
 20
 21      @staticmethod
 22      def _clamp(value: int, low: int, high: int) -> int:
 23          return max(low, min(value, high))
```

- **1**: Описание.
- **4**: Класс пределов.
- **5**: Минимум и максимум клетки в пикселях.
- **6**: Минимум и максимум стороны поля в клетках.
- **7**: Запас по ширине на рамку.
- **8**: Запас по высоте на заголовок окна и панель задач.
- **9**: Высота игровой панели.
- **11**: Конструктор получает размер экрана.
- **12**: Доступная ширина поля.
- **13**: Доступная высота.
- **15**: Сколько клеток помещается в ширину.
- **16**: `//` деление нацело, затем ограничение диапазоном.
- **18**: То же в высоту.
- **19**: Та же формула для высоты.
- **21**: Статический метод: `self` не нужен.
- **22**: Помощник «зажать число в границы».
- **23**: Сначала не больше `high`, потом не меньше `low`.

## 5.8. model/settings.py: настройки

[Открыть на GitHub](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/model/settings.py)

### Конструктор


```python
  1  """Настройки игры и правила их изменения."""
  2  from model.levels import Level
  3  from model.screen_limits import ScreenLimits
  4
  5
  6  class Settings:
  7      CHORDS = ("left", "both")
  8      LANGUAGES = ("en", "ru", "fr", "de", "es", "it")
  9      CELL_STEP = 5
 10      FAST_FACTOR = 10
 11
 12      def __init__(self, level=Level.BEGINNER, cell_size=30, width=9, height=9,
 13                   mines=10, chord="left", language="en"):
 14          self.level = level
 15          self.cell_size = cell_size
 16          self.width, self.height, self.mines = width, height, mines
 17          self.chord = chord
 18          self.language = language
 19          if self.locked:
 20              self.set_level(level)
```

- **1**: Описание.
- **2**: Уровни.
- **3**: Пределы.
- **6**: Класс настроек.
- **7**: Допустимые режимы аккорда.
- **8**: Допустимые языки.
- **9**: Шаг размера клетки.
- **10**: Множитель при Shift.
- **12**: Конструктор; значения после `=` берутся, если аргумент не передан.
- **13**: Продолжение списка параметров.
- **14**: Уровень.
- **15**: Размер клетки.
- **16**: Три атрибута одним присваиванием.
- **17**: Режим аккорда.
- **18**: Язык.
- **19**: Уровень стандартный?
- **20**: Тогда поле и мины берём из уровня, что бы ни передали.

### Изменение значений


```python
 22      @property
 23      def locked(self) -> bool:
 24          """На стандартных уровнях поле и мины не меняются."""
 25          return self.level != Level.CUSTOM
 26
 27      def set_level(self, level: Level) -> None:
 28          self.level = level
 29          self.width, self.height, self.mines = level.preset
 30
 31      def change(self, name: str, direction: int, limits: ScreenLimits,
 32                 fast: bool = False) -> None:
 33          """Меняет параметр на один шаг (direction: -1 или 1)."""
 34          step = direction * (self.FAST_FACTOR if fast else 1)
 35          if name == "level":
 36              self.set_level(self._cycle(tuple(Level), self.level, direction))
 37              self.fit_to(limits)
 38          elif name == "chord":
 39              self.chord = self._cycle(self.CHORDS, self.chord, direction)
 40          elif name == "language":
 41              self.language = self._cycle(self.LANGUAGES, self.language, direction)
 42          elif name == "cell_size":
 43              self.cell_size = self._clamp(
 44                  self.cell_size + step * self.CELL_STEP,
 45                  limits.MIN_CELL, limits.MAX_CELL)
 46          elif not self.locked:
 47              self._change_field(name, step, limits)
```

- **22**: Свойство.
- **23**: `locked` значит «поле менять нельзя».
- **24**: Описание.
- **25**: Истина для всех уровней, кроме Custom.
- **27**: Установка уровня.
- **28**: Запоминаем уровень.
- **29**: Подставляем его ширину, высоту и мины.
- **31**: Изменить параметр по имени.
- **32**: `fast` по умолчанию выключен.
- **33**: Описание.
- **34**: Шаг: направление, умноженное на 10 или 1.
- **35**: Меняют уровень?
- **36**: Берём следующий по кругу.
- **37**: Проверяем, помещается ли поле.
- **38**: Аккорд?
- **39**: Переключаем по кругу.
- **40**: Язык?
- **41**: Следующий язык.
- **42**: Размер клетки?
- **43**: Новое значение с ограничением:
- **44**: прибавляем шаг × 5 пикселей,
- **45**: границы 15 и 90.
- **46**: Иначе это ширина, высота или мины; менять можно только в Custom.
- **47**: Передаём помощнику.

### Подгонка и преобразование в словарь


```python
 49      def fit_to(self, limits: ScreenLimits) -> None:
 50          """Урезает поле Custom, не помещающееся даже при минимальной клетке."""
 51          if not self.locked:
 52              self.width = min(self.width, limits.max_width(limits.MIN_CELL))
 53              self.height = min(self.height, limits.max_height(limits.MIN_CELL))
 54              self._fit_mines()
 55
 56      def to_dict(self) -> dict:
 57          return {
 58              "level": self.level.value, "cell_size": self.cell_size,
 59              "width": self.width, "height": self.height, "mines": self.mines,
 60              "chord": self.chord, "language": self.language,
 61          }
```

- **49**: Уместить поле в экран.
- **50**: Описание.
- **51**: Только Custom.
- **52**: Ширина не больше, чем помещается при самой мелкой клетке.
- **53**: Так же высота.
- **54**: Мин не должно стать больше, чем клеток минус одна.
- **56**: Превратить объект в словарь для JSON.
- **57**: Начало словаря.
- **58**: `value` это строка уровня.
- **59**: Размеры и мины.
- **60**: Аккорд и язык.
- **61**: Конец словаря.

### Загрузка из словаря


```python
 63      @classmethod
 64      def from_dict(cls, data) -> "Settings":
 65          """Неверное значение заменяется значением по умолчанию."""
 66          settings = cls()
 67          if not isinstance(data, dict):
 68              return settings
 69          level = data.get("level")
 70          if level in [item.value for item in Level]:
 71              settings.set_level(Level(level))
 72          ranges = {"cell_size": (ScreenLimits.MIN_CELL, ScreenLimits.MAX_CELL)}
 73          if not settings.locked:
 74              side = (ScreenLimits.MIN_SIDE, ScreenLimits.MAX_SIDE)
 75              ranges.update(width=side, height=side,
 76                            mines=(1, ScreenLimits.MAX_SIDE ** 2 - 1))
 77          for name, (low, high) in ranges.items():
 78              value = data.get(name)
 79              if type(value) is int and low <= value <= high:
 80                  setattr(settings, name, value)
 81          if settings.width * settings.height < 2:
 82              settings.width, settings.height = Level.CUSTOM.preset[:2]
 83          settings._fit_mines()
 84          for name, allowed in (("chord", cls.CHORDS), ("language", cls.LANGUAGES)):
 85              if data.get(name) in allowed:
 86                  setattr(settings, name, data[name])
 87          return settings
```

- **63**: Метод класса: получает сам класс `cls`.
- **64**: Альтернативный конструктор из словаря.
- **65**: Описание.
- **66**: Настройки по умолчанию.
- **67**: Данные не словарь?
- **68**: Возвращаем стандартные.
- **69**: `get` вернёт `None`, если ключа нет.
- **70**: Уровень известен? Список строится генератором.
- **71**: `Level("expert")` находит элемент по значению.
- **72**: Словарь «имя → (мин, макс)»; клетка проверяется всегда.
- **73**: Для Custom
- **74**: берём общие границы сторон,
- **75**: добавляем ширину и высоту
- **76**: и мины (`**` это степень: не больше 9999).
- **77**: Перебираем проверяемые поля.
- **78**: Берём значение из файла.
- **79**: `type(value) is int` отсекает строки, дроби и `True`/`False`.
- **80**: `setattr` присваивает атрибут по имени, заданному строкой.
- **81**: Поле из одной клетки?
- **82**: Берём 9×9; `[:2]` это первые два элемента.
- **83**: Ограничиваем число мин.
- **84**: Пары «имя, разрешённые значения».
- **85**: Значение из файла в списке?
- **86**: Принимаем.
- **87**: Готовый объект.

### Помощники


```python
 89      def _change_field(self, name: str, step: int, limits: ScreenLimits) -> None:
 90          if name == "mines":
 91              self.mines += step
 92          else:
 93              other = self.height if name == "width" else self.width
 94              low = 2 if other == 1 else limits.MIN_SIDE  # не меньше двух клеток
 95              high = (limits.max_width(limits.MIN_CELL) if name == "width"
 96                      else limits.max_height(limits.MIN_CELL))
 97              setattr(self, name,
 98                      self._clamp(getattr(self, name) + step, low, max(low, high)))
 99          self._fit_mines()
100
101      def _fit_mines(self) -> None:
102          self.mines = self._clamp(self.mines, 1, self.width * self.height - 1)
103
104      @staticmethod
105      def _clamp(value: int, low: int, high: int) -> int:
106          return max(low, min(value, high))
107
108      @staticmethod
109      def _cycle(values: tuple, current, direction: int):
110          return values[(values.index(current) + direction) % len(values)]
```

- **89**: Изменение поля Custom.
- **90**: Мины?
- **91**: Меняем напрямую, ограничим в конце.
- **92**: Иначе ширина или высота.
- **93**: Берём вторую сторону.
- **94**: Если она 1, то эта не меньше 2.
- **95**: Максимум зависит от того, какую сторону меняем:
- **96**: ширину или высоту.
- **97**: Присваиваем по имени
- **98**: значение, зажатое в границы; `max(low, high)` защищает от крошечного экрана.
- **99**: После любого изменения проверяем мины.
- **101**: Ограничение мин.
- **102**: От 1 до «клеток минус одна», чтобы оставалась безопасная.
- **104**: Статический метод.
- **105**: Зажать в границы.
- **106**: Та же формула, что в `ScreenLimits`.
- **108**: Статический метод.
- **109**: Следующее значение по кругу.
- **110**: Номер текущего плюс направление, по остатку от длины.

## 5.9. model/settings_store.py: файл настроек

[Открыть на GitHub](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/model/settings_store.py)


```python
  1  """Хранение настроек в JSON."""
  2  import json
  3  from pathlib import Path
  4
  5  from model.settings import Settings
  6
  7
  8  class SettingsStore:
  9      def __init__(self, path):
 10          self.path = Path(path)
 11
 12      def load(self) -> Settings:
 13          try:
 14              data = json.loads(self.path.read_text(encoding="utf-8"))
 15          except (OSError, ValueError):
 16              return Settings()
 17          return Settings.from_dict(data)
 18
 19      def save(self, settings: Settings) -> bool:
 20          """Возвращает False, если файл записать не удалось."""
 21          try:
 22              self.path.write_text(json.dumps(settings.to_dict(), indent=2),
 23                                   encoding="utf-8")
 24          except OSError:
 25              return False
 26          return True
```

- **1**: Описание.
- **2**: Модуль формата JSON.
- **3**: Пути.
- **5**: Класс настроек.
- **8**: Класс хранилища.
- **9**: Конструктор получает путь.
- **10**: Приводим к `Path`.
- **12**: Загрузка, возвращает `Settings`.
- **13**: Пробуем
- **14**: прочитать текст в UTF-8 и разобрать JSON.
- **15**: Ошибка файла (`OSError`) или содержимого (`ValueError`)
- **16**: даёт настройки по умолчанию.
- **17**: Проверяем каждое значение.
- **19**: Сохранение.
- **20**: Описание.
- **21**: Пробуем
- **22**: превратить настройки в JSON с отступом 2
- **23**: и записать в UTF-8.
- **24**: Не получилось (нет прав, нет папки)?
- **25**: Сообщаем `False`.
- **26**: Успех.

## 5.10. model/translator.py: переводы

[Открыть на GitHub](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/model/translator.py)


```python
  1  """Переводы надписей."""
  2  import json
  3  from pathlib import Path
  4
  5
  6  class Translator:
  7      DEFAULT_LANGUAGE = "en"
  8
  9      def __init__(self, path, language: str = DEFAULT_LANGUAGE):
 10          try:
 11              data = json.loads(Path(path).read_text(encoding="utf-8"))
 12          except (OSError, ValueError):
 13              data = {}
 14          self.texts = data if isinstance(data, dict) else {}
 15          self.language = language
 16
 17      def set_language(self, language: str) -> None:
 18          self.language = language
 19
 20      def tr(self, key: str) -> str:
 21          """Текст на выбранном языке, иначе английский, иначе сам ключ."""
 22          fallback = self.texts.get(self.DEFAULT_LANGUAGE, {}).get(key, key)
 23          return self.texts.get(self.language, {}).get(key, fallback)
```

- **1**: Описание.
- **2**: JSON.
- **3**: Пути.
- **6**: Класс переводчика.
- **7**: Запасной язык.
- **9**: Конструктор: путь и язык.
- **10**: Пробуем
- **11**: прочитать переводы.
- **12**: Ошибка чтения
- **13**: даёт пустой словарь.
- **14**: Принимаем только словарь.
- **15**: Запоминаем язык.
- **17**: Смена языка.
- **18**: Присваивание.
- **20**: `tr` возвращает надпись по ключу.
- **21**: Описание.
- **22**: Запасной вариант: английский, а если и там нет, сам ключ.
- **23**: Сначала выбранный язык, иначе запасной вариант.

## 5.11. model/display_scale.py: масштаб

[Открыть на GitHub](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/model/display_scale.py)


```python
  1  """Масштаб поля: размер клетки на экране."""
  2  from model.screen_limits import ScreenLimits
  3
  4
  5  class DisplayScale:
  6      """Считается при старте игры, настройки игрока не меняет."""
  7
  8      def __init__(self, limits: ScreenLimits, settings_window: tuple):
  9          self.limits = limits
 10          self.window_width, self.window_height = settings_window
 11
 12      def cell_size(self, settings) -> int:
 13          cell = settings.cell_size
 14          width, height = settings.width, settings.height
 15          panel = self.limits.PANEL_HEIGHT
 16          if (width * cell <= self.window_width
 17                  and height * cell + panel <= self.window_height):
 18              grown = min(self.window_width // width,
 19                          (self.window_height - panel) // height,
 20                          self.limits.MAX_CELL)
 21              cell = max(cell, grown)
 22          return max(1, min(cell, self.limits.field_width // width,
 23                            self.limits.field_height // height))
```

- **1**: Описание.
- **2**: Пределы экрана.
- **5**: Класс масштаба.
- **6**: Описание: настройки игрока не меняет.
- **8**: Конструктор: пределы и размер окна меню.
- **9**: Запоминаем пределы.
- **10**: Распаковываем ширину и высоту окна.
- **12**: Рассчитать клетку.
- **13**: Начинаем с выбора игрока.
- **14**: Размеры поля.
- **15**: Высота панели.
- **16**: Поле по ширине помещается в окно меню
- **17**: и по высоте вместе с панелью?
- **18**: Наибольшая клетка по ширине,
- **19**: по высоте
- **20**: и не больше 90.
- **21**: Увеличиваем, но не уменьшаем.
- **22**: Ограничиваем экраном по ширине
- **23**: и по высоте; не меньше 1.

## 5.12. model/board.py: поле

[Открыть на GitHub](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/model/board.py)

### Создание


```python
  1  """Игровое поле: мины, числа, открытие, флажки и аккорд.
  2
  3  Клетка задаётся парой (столбец, строка).
  4  """
  5
  6
  7  class Board:
  8      def __init__(self, width: int, height: int, mines: int, rng):
  9          self.width, self.height = width, height
 10          cells = [(column, row) for row in range(height) for column in range(width)]
 11          self.mine_cells = frozenset(rng.sample(cells, mines))
 12          self.exploded = None
 13          self._opened = set()
 14          self._flagged = set()
 15
 16      @classmethod
 17      def from_mines(cls, width: int, height: int, mine_cells) -> "Board":
 18          """Поле с заданными минами."""
 19          board = cls(width, height, 0, _NoMines())
 20          board.mine_cells = frozenset(mine_cells)
 21          return board
```

- **1**: Описание модуля.
- **3**: Договорённость: клетка это (столбец, строка).
- **4**: Конец описания.
- **7**: Класс поля.
- **8**: Размеры, число мин и генератор случайных чисел.
- **9**: Запоминаем размеры.
- **10**: Список всех клеток: внешний цикл по строкам, внутренний по столбцам.
- **11**: `sample` берёт `mines` разных клеток; `frozenset` делает набор неизменяемым.
- **12**: Взрыва ещё не было.
- **13**: Открытых нет.
- **14**: Флажков нет.
- **16**: Метод класса.
- **17**: Другой конструктор: мины заданы явно (для тестов и будущего решателя).
- **18**: Описание.
- **19**: Создаём поле с 0 мин, подставив «пустой генератор».
- **20**: Кладём заданные мины.
- **21**: Возвращаем поле.

### Вопросы к полю


```python
 23      @property
 24      def flags(self) -> int:
 25          return len(self._flagged)
 26
 27      @property
 28      def cleared(self) -> bool:
 29          """Открыты все клетки без мин."""
 30          safe = self.width * self.height - len(self.mine_cells)
 31          return len(self._opened - self.mine_cells) == safe
 32
 33      def is_mine(self, cell) -> bool:
 34          return cell in self.mine_cells
 35
 36      def is_open(self, cell) -> bool:
 37          return cell in self._opened
 38
 39      def is_flagged(self, cell) -> bool:
 40          return cell in self._flagged
 41
 42      def neighbours(self, cell) -> list:
 43          column, row = cell
 44          return [(c, r)
 45                  for r in range(max(0, row - 1), min(self.height, row + 2))
 46                  for c in range(max(0, column - 1), min(self.width, column + 2))
 47                  if (c, r) != cell]
 48
 49      def number(self, cell) -> int:
 50          return sum(near in self.mine_cells for near in self.neighbours(cell))
```

- **23**: Свойство.
- **24**: Число флажков.
- **25**: `len` считает элементы.
- **27**: Свойство.
- **28**: Поле расчищено?
- **29**: Описание.
- **30**: Сколько клеток без мин.
- **31**: `-` у множеств убирает мины из открытых; сравниваем количество.
- **33**: Есть ли мина.
- **34**: `in` проверяет принадлежность множеству.
- **36**: Открыта ли клетка.
- **37**: Проверка.
- **39**: Стоит ли флажок.
- **40**: Проверка.
- **42**: Список соседей.
- **43**: Распаковываем координаты.
- **44**: Начало генератора списка.
- **45**: Строки от `row-1` до `row+1` в пределах поля (`range` не включает конец).
- **46**: Столбцы так же.
- **47**: Саму клетку исключаем.
- **49**: Число в клетке.
- **50**: `True` считается как 1, поэтому сумма равна числу мин вокруг.

### Действия


```python
 52      def open(self, cell) -> None:
 53          """Открывает клетку; пустая область раскрывается без рекурсии."""
 54          if cell in self._opened or cell in self._flagged:
 55              return
 56          self._opened.add(cell)
 57          if cell in self.mine_cells:
 58              self.exploded = self.exploded or cell
 59              return
 60          stack = [cell]
 61          while stack:
 62              current = stack.pop()
 63              if self.number(current):
 64                  continue
 65              for near in self.neighbours(current):
 66                  if near not in self._opened and near not in self._flagged:
 67                      self._opened.add(near)
 68                      stack.append(near)
 69
 70      def toggle_flag(self, cell) -> None:
 71          if cell not in self._opened:
 72              self._flagged ^= {cell}
 73
 74      def chord(self, cell) -> None:
 75          """Открывает соседей числа, если флажков вокруг ровно столько же."""
 76          if cell not in self._opened or not self.number(cell):
 77              return
 78          near = self.neighbours(cell)
 79          if sum(item in self._flagged for item in near) == self.number(cell):
 80              for item in near:
 81                  self.open(item)
 82
 83      def flag_all_mines(self) -> None:
 84          self._flagged = set(self.mine_cells)
 85
 86
 87  class _NoMines:
 88      """Замена генератора для поля с заданными минами."""
 89
 90      @staticmethod
 91      def sample(cells, count) -> list:
 92          return []
```

- **52**: Открыть клетку.
- **53**: Описание.
- **54**: Уже открыта или с флажком?
- **55**: Выходим.
- **56**: Отмечаем открытой.
- **57**: Мина?
- **58**: Запоминаем первую взорвавшуюся: `or` оставит старое значение, если оно есть.
- **59**: Дальше не раскрываем.
- **60**: Стек клеток для обработки.
- **61**: Пока он не пуст.
- **62**: `pop` берёт последнюю.
- **63**: У неё есть число (не 0)?
- **64**: Соседей не раскрываем.
- **65**: Для пустой клетки перебираем соседей.
- **66**: Закрыт и без флажка?
- **67**: Открываем.
- **68**: И обработаем позже.
- **70**: Флажок.
- **71**: Только на закрытой клетке.
- **72**: `^=` с множеством: если клетка есть, убрать, если нет, добавить.
- **74**: Аккорд.
- **75**: Описание.
- **76**: Клетка закрыта или пустая?
- **77**: Ничего не делаем.
- **78**: Соседи.
- **79**: Флажков вокруг столько же, сколько число?
- **80**: Для каждого соседа
- **81**: открываем (флажки `open` пропустит сам).
- **83**: Флажки на все мины при победе.
- **84**: Копия множества мин.
- **87**: Маленький служебный класс-заглушка.
- **88**: Описание.
- **90**: Статический метод.
- **91**: Та же «форма», что у `random.sample`.
- **92**: Всегда пустой список: мин нет.

## 5.13. model/game.py: партия

[Открыть на GitHub](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/model/game.py)

### Состояния и конструктор


```python
  1  """Партия: состояние, таймер и счётчик мин."""
  2  from enum import Enum
  3
  4  from model.board import Board
  5
  6
  7  class GameState(Enum):
  8      READY = "ready"
  9      PLAYING = "playing"
 10      WON = "won"
 11      LOST = "lost"
 12
 13
 14  class Game:
 15      MAX_TIME = 999
 16
 17      def __init__(self, settings, rng, clock, board: Board = None):
 18          self.settings = settings
 19          self.rng = rng
 20          self.clock = clock  # функция, возвращающая секунды
 21          self.new_game()
 22          if board is not None:
 23              self.board = board
```

- **1**: Описание.
- **2**: `Enum`.
- **4**: Поле.
- **7**: Перечисление состояний.
- **8**: Ещё не открывали.
- **9**: Идёт игра.
- **10**: Победа.
- **11**: Поражение.
- **14**: Класс партии.
- **15**: Предел таймера.
- **17**: Настройки, случайность, часы и необязательное готовое поле.
- **18**: Запоминаем настройки.
- **19**: И генератор.
- **20**: `clock` это функция, дающая секунды.
- **21**: Создаём новую партию.
- **22**: Передали готовое поле (тесты)?
- **23**: Подменяем.

### Свойства и таймер


```python
 25      @property
 26      def over(self) -> bool:
 27          return self.state in (GameState.WON, GameState.LOST)
 28
 29      @property
 30      def mines_left(self) -> int:
 31          return len(self.board.mine_cells) - self.board.flags
 32
 33      def new_game(self) -> None:
 34          s = self.settings
 35          self.board = Board(s.width, s.height, s.mines, self.rng)
 36          self.state = GameState.READY
 37          self._started = self._finished = None
 38
 39      def elapsed(self) -> int:
 40          if self._started is None:
 41              return 0
 42          end = self.clock() if self._finished is None else self._finished
 43          return min(int(end - self._started), self.MAX_TIME)
```

- **25**: Свойство.
- **26**: Окончена ли партия.
- **27**: Да, если победа или поражение.
- **29**: Свойство.
- **30**: Счётчик мин.
- **31**: Мины минус флажки; может быть отрицательным.
- **33**: Новая партия.
- **34**: Короткое имя для настроек.
- **35**: Новое поле с новыми минами.
- **36**: Состояние «готово».
- **37**: Время начала и конца неизвестно.
- **39**: Прошедшие секунды.
- **40**: Не начали?
- **41**: Ноль.
- **42**: Конец это «сейчас» или момент окончания.
- **43**: Целые секунды, не больше 999.

### Ходы


```python
 45      def open(self, cell) -> None:
 46          if self.over or self.board.is_flagged(cell):
 47              return
 48          if self.state == GameState.READY:
 49              self.state = GameState.PLAYING
 50              self._started = self.clock()
 51          self.board.open(cell)
 52          self._check_end()
 53
 54      def toggle_flag(self, cell) -> None:
 55          if not self.over:
 56              self.board.toggle_flag(cell)
 57
 58      def chord(self, cell) -> None:
 59          if self.state == GameState.PLAYING:
 60              self.board.chord(cell)
 61              self._check_end()
 62
 63      def _check_end(self) -> None:
 64          if self.board.exploded is not None:
 65              self.state = GameState.LOST
 66          elif self.board.cleared:
 67              self.state = GameState.WON
 68              self.board.flag_all_mines()
 69          else:
 70              return
 71          self._finished = self.clock()
```

- **45**: Открыть клетку.
- **46**: Игра окончена или там флажок?
- **47**: Ничего.
- **48**: Первый ход?
- **49**: Начинаем игру.
- **50**: Засекаем время.
- **51**: Поле открывает клетку.
- **52**: Проверяем итог.
- **54**: Флажок.
- **55**: Пока игра не окончена.
- **56**: Передаём полю.
- **58**: Аккорд.
- **59**: Только во время игры.
- **60**: Поле выполняет аккорд.
- **61**: Проверяем итог.
- **63**: Проверка конца.
- **64**: Был взрыв?
- **65**: Поражение.
- **66**: Всё расчищено?
- **67**: Победа.
- **68**: Расставляем флажки.
- **69**: Иначе
- **70**: выходим, игра продолжается.
- **71**: Фиксируем время окончания (сюда доходим только при конце игры).

## 5.14. model/board_layout.py: геометрия

[Открыть на GitHub](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/model/board_layout.py)


```python
  1  """Геометрия игрового окна в пикселях."""
  2
  3
  4  class BoardLayout:
  5      SMILEY_MARGIN = 8
  6
  7      def __init__(self, width: int, height: int, cell_size: int,
  8                   panel_height: int, min_width: int):
  9          self.columns, self.rows = width, height
 10          self.cell_size = cell_size
 11          self.panel_height = panel_height
 12          field_width = width * cell_size
 13          self.window_size = (max(field_width, min_width),
 14                              height * cell_size + panel_height)
 15          self.left = (self.window_size[0] - field_width) // 2
 16
 17      @property
 18      def smiley_rect(self) -> tuple:
 19          side = self.panel_height - 2 * self.SMILEY_MARGIN
 20          return ((self.window_size[0] - side) // 2, self.SMILEY_MARGIN, side, side)
 21
 22      def cell_rect(self, cell) -> tuple:
 23          column, row = cell
 24          size = self.cell_size
 25          return (self.left + column * size, self.panel_height + row * size,
 26                  size, size)
 27
 28      def cell_at(self, point):
 29          """Клетка под точкой или None."""
 30          column = (point[0] - self.left) // self.cell_size
 31          row = (point[1] - self.panel_height) // self.cell_size
 32          if 0 <= column < self.columns and 0 <= row < self.rows:
 33              return column, row
 34          return None
```

- **1**: Описание.
- **4**: Класс геометрии.
- **5**: Отступ смайлика.
- **7**: Ширина и высота в клетках, размер клетки,
- **8**: высота панели, минимальная ширина окна.
- **9**: Столбцы и строки.
- **10**: Размер клетки.
- **11**: Высота панели.
- **12**: Ширина поля в пикселях.
- **13**: Ширина окна не меньше минимальной,
- **14**: высота равна полю плюс панель.
- **15**: Отступ слева для центрирования.
- **17**: Свойство.
- **18**: Прямоугольник смайлика.
- **19**: Сторона квадрата.
- **20**: (x, y, ширина, высота), по центру панели.
- **22**: Прямоугольник клетки.
- **23**: Распаковка.
- **24**: Короткое имя.
- **25**: x: отступ плюс столбцы; y: панель плюс строки.
- **26**: Ширина и высота клетки.
- **28**: Обратная задача: клетка по точке.
- **29**: Описание.
- **30**: Номер столбца: деление нацело.
- **31**: Номер строки.
- **32**: Внутри поля?
- **33**: Возвращаем клетку.
- **34**: Мимо.

## 5.15. view/theme.py: цвета

[Открыть на GitHub](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/view/theme.py)


```python
  1  """Палитра темы. Пока только классика Windows (другие темы: #7)."""
  2
  3
  4  class Theme:
  5      FACE = (192, 192, 192)
  6      LIGHT = (255, 255, 255)
  7      DARK = (128, 128, 128)
  8      BLACK = (0, 0, 0)
  9      FLAG = (255, 0, 0)
 10      EXPLODED = (255, 0, 0)
 11      DIGIT_ON = (255, 30, 30)
 12      DIGIT_OFF = (70, 0, 0)
 13      SMILEY = (255, 255, 0)
 14      NUMBERS = {
 15          1: (0, 0, 255), 2: (0, 128, 0), 3: (255, 0, 0), 4: (0, 0, 128),
 16          5: (128, 0, 0), 6: (0, 128, 128), 7: (0, 0, 0), 8: (128, 128, 128),
 17      }
```

- **1**: Описание; другие темы запланированы в #7.
- **4**: Класс палитры.
- **5**: Серый фон клеток (красный, зелёный, синий от 0 до 255).
- **6**: Белые блики.
- **7**: Тёмные тени и рамки.
- **8**: Чёрный.
- **9**: Флажок красный.
- **10**: Фон взорвавшейся мины.
- **11**: Горящий сегмент цифры.
- **12**: Погасший сегмент.
- **13**: Жёлтый смайлик.
- **14**: Словарь «число → цвет».
- **15**: Цвета чисел 1–4.
- **16**: Цвета чисел 5–8.
- **17**: Конец словаря.

## 5.16. view/settings_view.py: экран настроек

[Открыть на GitHub](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/view/settings_view.py)

### Константы и конструктор


```python
  1  """Экран настроек."""
  2  import pygame
  3
  4
  5  class SettingsView:
  6      SIZE = (640, 520)
  7      BACKGROUND = (0, 0, 0)
  8      TEXT = (220, 220, 220)
  9      VALUE = (255, 255, 0)
 10      LOCKED = (110, 110, 110)
 11      SELECTED = (100, 255, 100)
 12      ROW_TOP, ROW_STEP = 90, 44
 13      NAME_X, LEFT_X, VALUE_X, RIGHT_X = 50, 340, 450, 560
 14      LANGUAGE_NAMES = {
 15          "en": "English", "ru": "Русский", "fr": "Français",
 16          "de": "Deutsch", "es": "Español", "it": "Italiano",
 17      }
 18
 19      def __init__(self, translator):
 20          self.translator = translator
 21          self.title_font = pygame.font.SysFont("arial", 40, bold=True)
 22          self.font = pygame.font.SysFont("arial", 24)
 23          self.hint_font = pygame.font.SysFont("arial", 16)
 24          self.hitboxes = []  # (прямоугольник, строка, направление)
```

- **1**: Описание.
- **2**: pygame.
- **5**: Класс художника меню.
- **6**: Размер окна.
- **7**: Чёрный фон.
- **8**: Цвет названий.
- **9**: Жёлтые значения.
- **10**: Серый для заблокированных.
- **11**: Зелёная рамка выбранной строки.
- **12**: Отступ первой строки и шаг между строками.
- **13**: Координаты X: название, `<`, значение, `>`.
- **14**: Названия языков на самих языках.
- **15**: Английский, русский, французский.
- **16**: Немецкий, испанский, итальянский.
- **17**: Конец словаря.
- **19**: Конструктор.
- **20**: Переводчик.
- **21**: Крупный жирный шрифт заголовка.
- **22**: Основной шрифт.
- **23**: Шрифт подсказки.
- **24**: Список областей для щелчка.

### Рисование и попадание


```python
 26      def draw(self, surface, settings, rows: tuple, selected: int) -> None:
 27          tr = self.translator.tr
 28          surface.fill(self.BACKGROUND)
 29          self.hitboxes = []
 30          self._text(surface, tr("title"), self.title_font, self.TEXT,
 31                     (self.SIZE[0] // 2, 45), 600)
 32          for index, row in enumerate(rows):
 33              y = self.ROW_TOP + index * self.ROW_STEP + 20
 34              if row == "start":
 35                  area = pygame.Rect(170, y - 4, 300, 56)
 36                  self._text(surface, tr("start"), self.title_font, self.TEXT,
 37                             area.center, 280)
 38                  self.hitboxes.append((area, index, 0))
 39              else:
 40                  area = pygame.Rect(30, y - 19, 580, 38)
 41                  self._draw_row(surface, settings, row, index, y)
 42              if index == selected:
 43                  pygame.draw.rect(surface, self.SELECTED, area, 2)
 44          self._text(surface, tr("hint"), self.hint_font, self.LOCKED,
 45                     (self.SIZE[0] // 2, self.SIZE[1] - 18), 620)
 46
 47      def hit(self, position):
 48          """Строка и направление под указателем мыши или None."""
 49          for area, row, direction in self.hitboxes:
 50              if area.collidepoint(position):
 51                  return row, direction
 52          return None
```

- **26**: Нарисовать меню.
- **27**: Короткое имя метода перевода.
- **28**: Заливаем фон.
- **29**: Очищаем старые области.
- **30**: Заголовок:
- **31**: по центру сверху, ширина до 600.
- **32**: `enumerate` даёт номер и имя строки.
- **33**: Вертикальная координата строки.
- **34**: Это кнопка старта?
- **35**: Её прямоугольник.
- **36**: Надпись крупным шрифтом
- **37**: по центру прямоугольника.
- **38**: Запоминаем область; направление 0.
- **39**: Обычная строка.
- **40**: Прямоугольник строки.
- **41**: Рисуем название, значение и стрелки.
- **42**: Строка выбрана?
- **43**: Обводим рамкой толщиной 2.
- **44**: Подсказка внизу,
- **45**: по центру, ширина до 620.
- **47**: Что под мышью.
- **48**: Описание.
- **49**: Перебираем области.
- **50**: Точка внутри?
- **51**: Возвращаем строку и направление.
- **52**: Ничего не найдено.

### Строка, значение, текст


```python
 54      def _draw_row(self, surface, settings, row: str, index: int, y: int) -> None:
 55          locked = settings.locked and row in ("width", "height", "mines")
 56          color = self.LOCKED if locked else self.VALUE
 57          name = self.translator.tr(row)
 58          image = self._fit(self.font.render(name, True, self.TEXT), 250)
 59          surface.blit(image, image.get_rect(midleft=(self.NAME_X, y)))
 60          self._text(surface, self._value(settings, row), self.font, color,
 61                     (self.VALUE_X, y), 180)
 62          for x, sign, direction in ((self.LEFT_X, "<", -1), (self.RIGHT_X, ">", 1)):
 63              self._text(surface, sign, self.font, color, (x, y), 30)
 64              self.hitboxes.append(
 65                  (pygame.Rect(x - 18, y - 18, 36, 36), index, direction))
 66
 67      def _value(self, settings, row: str) -> str:
 68          if row == "level":
 69              return self.translator.tr(settings.level.value)
 70          if row == "chord":
 71              return self.translator.tr(f"chord_{settings.chord}")
 72          if row == "language":
 73              return self.LANGUAGE_NAMES[settings.language]
 74          return str(getattr(settings, row))
 75
 76      def _text(self, surface, text, font, color, center, max_width) -> None:
 77          image = self._fit(font.render(text, True, color), max_width)
 78          surface.blit(image, image.get_rect(center=center))
 79
 80      @staticmethod
 81      def _fit(image, max_width: int):
 82          """Сжимает надпись, не помещающуюся в своё место."""
 83          if image.get_width() <= max_width:
 84              return image
 85          height = image.get_height() * max_width // image.get_width()
 86          return pygame.transform.smoothscale(image, (max_width, height))
```

- **54**: Нарисовать одну строку.
- **55**: Заблокирована ли (ширина, высота, мины на стандартном уровне).
- **56**: Цвет значения.
- **57**: Переведённое название.
- **58**: `render` делает картинку из текста, `_fit` сжимает до 250 пикселей.
- **59**: Выводим, выровняв по левому краю и середине.
- **60**: Значение,
- **61**: по центру колонки значений.
- **62**: Два прохода: левая и правая стрелки.
- **63**: Рисуем знак.
- **64**: Запоминаем область щелчка
- **65**: 36×36 пикселей.
- **67**: Текст значения строки.
- **68**: Уровень?
- **69**: Переводим.
- **70**: Аккорд?
- **71**: Ключ `chord_left` или `chord_both`.
- **72**: Язык?
- **73**: Его название.
- **74**: Числа берём из настроек по имени.
- **76**: Вывод текста по центру точки.
- **77**: Картинка текста с ограничением ширины.
- **78**: `blit` копирует её на поверхность.
- **80**: Статический метод.
- **81**: Уместить картинку.
- **82**: Описание.
- **83**: Помещается?
- **84**: Оставляем как есть.
- **85**: Новая высота с сохранением пропорций.
- **86**: Плавное уменьшение.

## 5.17. view/game_view.py: игровой экран

[Открыть на GitHub](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/view/game_view.py)

### Кадр


```python
  1  """Игровой экран. Только читает модель."""
  2  import pygame
  3
  4  from model.game import GameState
  5  from view.cell_painter import CellPainter
  6  from view.panel_painter import PanelPainter
  7
  8
  9  class GameView:
 10      MIN_WIDTH = 240
 11      PANEL_PADDING = 8
 12
 13      def __init__(self, theme):
 14          self.theme = theme
 15          self.panel = PanelPainter(theme)
 16          self.cells = None
 17
 18      def draw(self, surface, game, layout, cursor) -> None:
 19          if self.cells is None or self.cells.size != layout.cell_size:
 20              self.cells = CellPainter(self.theme, layout.cell_size)
 21          surface.fill(self.theme.FACE)
 22          self._draw_panel(surface, game, layout)
 23          board = game.board
 24          for row in range(board.height):
 25              for column in range(board.width):
 26                  cell = (column, row)
 27                  surface.blit(self._image(game, cell), layout.cell_rect(cell))
 28          pygame.draw.rect(surface, self.theme.BLACK, layout.cell_rect(cursor),
 29                           max(2, layout.cell_size // 15))
```

- **1**: Описание: view только читает модель.
- **2**: pygame.
- **4**: Состояния.
- **5**: Картинки клеток.
- **6**: Панель.
- **9**: Класс художника игры.
- **10**: Минимальная ширина окна.
- **11**: Отступ в панели.
- **13**: Конструктор с темой.
- **14**: Запоминаем тему.
- **15**: Художник панели.
- **16**: Картинок клеток пока нет.
- **18**: Нарисовать кадр.
- **19**: Картинок нет или изменился размер клетки?
- **20**: Создаём заново (кэш).
- **21**: Фон.
- **22**: Панель.
- **23**: Поле из партии.
- **24**: По строкам,
- **25**: по столбцам.
- **26**: Координаты клетки.
- **27**: Выбираем картинку и выводим в нужный прямоугольник.
- **28**: Чёрная рамка курсора:
- **29**: толщина зависит от клетки.

### Панель и выбор картинки


```python
 31      def _draw_panel(self, surface, game, layout) -> None:
 32          pad = self.PANEL_PADDING
 33          top = (layout.panel_height - self.panel.DIGIT_HEIGHT - 4) // 2
 34          self.panel.draw_counter(surface, game.mines_left, pad, top)
 35          right = layout.window_size[0] - pad - self.panel.counter_width()
 36          self.panel.draw_counter(surface, game.elapsed(), right, top)
 37          self.panel.draw_smiley(surface, layout.smiley_rect,
 38                                 game.state == GameState.WON,
 39                                 game.state == GameState.LOST)
 40
 41      def _image(self, game, cell):
 42          board, images = game.board, self.cells
 43          lost = game.state == GameState.LOST
 44          if board.is_flagged(cell):
 45              return images.wrong_flag if lost and not board.is_mine(cell) else images.flag
 46          if board.is_open(cell):
 47              if board.is_mine(cell):
 48                  return images.exploded if cell == board.exploded else images.mine
 49              return images.numbers[board.number(cell)]
 50          return images.mine if lost and board.is_mine(cell) else images.closed
```

- **31**: Рисование панели.
- **32**: Отступ.
- **33**: Центрируем счётчики по высоте.
- **34**: Слева счётчик мин.
- **35**: Координата правого счётчика.
- **36**: Таймер.
- **37**: Смайлик:
- **38**: очки при победе,
- **39**: крестики при поражении.
- **41**: Какую картинку показать.
- **42**: Поле и набор картинок.
- **43**: Проиграли?
- **44**: Флажок?
- **45**: При поражении неверный флажок перечёркнут, иначе обычный.
- **46**: Открыта?
- **47**: Мина?
- **48**: Взорвавшаяся на красном, прочие обычные.
- **49**: Число (0 это пустая клетка).
- **50**: Закрытая: при поражении показываем мину.

## 5.18. view/cell_painter.py: картинки клеток

[Открыть на GitHub](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/view/cell_painter.py)

### Заготовка всех картинок


```python
  1  """Изображения клеток одного размера."""
  2  import pygame
  3
  4
  5  class CellPainter:
  6      def __init__(self, theme, size: int):
  7          self.theme = theme
  8          self.size = size
  9          font = pygame.font.SysFont("arial", max(8, size * 3 // 4), bold=True)
 10          self.closed = self._raised()
 11          self.opened = self._flat(theme.FACE)
 12          self.flag = self._with_flag(self.closed.copy())
 13          self.mine = self._with_mine(self._flat(theme.FACE))
 14          self.exploded = self._with_mine(self._flat(theme.EXPLODED))
 15          self.wrong_flag = self._with_cross(self.flag.copy())
 16          self.numbers = {0: self.opened}
 17          for number, color in theme.NUMBERS.items():
 18              image = self._flat(theme.FACE)
 19              label = font.render(str(number), True, color)
 20              image.blit(label, label.get_rect(center=image.get_rect().center))
 21              self.numbers[number] = image
```

- **1**: Описание.
- **2**: pygame.
- **5**: Класс для одного размера клетки.
- **6**: Тема и размер.
- **7**: Запоминаем тему.
- **8**: И размер.
- **9**: Жирный шрифт 3/4 клетки, не меньше 8.
- **10**: Закрытая клетка.
- **11**: Открытая пустая.
- **12**: Флажок на копии закрытой.
- **13**: Мина на сером.
- **14**: Мина на красном.
- **15**: Перечёркнутый флажок.
- **16**: Для числа 0 берём пустую клетку.
- **17**: Для чисел 1–8 с их цветами.
- **18**: Плоская клетка.
- **19**: Картинка цифры; `True` включает сглаживание.
- **20**: Ставим цифру по центру.
- **21**: Кладём в словарь.

### Основы


```python
 23      def _raised(self):
 24          """Ненажатая кнопка: светлые верх и лево, тёмные низ и право."""
 25          image = pygame.Surface((self.size, self.size))
 26          rect = image.get_rect()
 27          edge = max(2, self.size // 10)
 28          image.fill(self.theme.DARK)
 29          pygame.draw.polygon(image, self.theme.LIGHT,
 30                              (rect.topleft, rect.topright, rect.bottomleft))
 31          pygame.draw.rect(image, self.theme.FACE, rect.inflate(-2 * edge, -2 * edge))
 32          return image
 33
 34      def _flat(self, color):
 35          image = pygame.Surface((self.size, self.size))
 36          image.fill(color)
 37          pygame.draw.rect(image, self.theme.DARK, image.get_rect(), 1)
 38          return image
 39
 40      def _points(self, *points) -> list:
 41          """Точки в долях клетки переводит в пиксели."""
 42          return [(x * self.size, y * self.size) for x, y in points]
```

- **23**: Выпуклая кнопка.
- **24**: Описание.
- **25**: Новый пустой квадрат.
- **26**: Его прямоугольник.
- **27**: Толщина кромки.
- **28**: Заливаем тёмным.
- **29**: Светлый треугольник
- **30**: по трём углам: верх и левая сторона.
- **31**: Серый центр; `inflate` с минусом уменьшает прямоугольник.
- **32**: Возвращаем картинку.
- **34**: Плоская клетка заданного цвета.
- **35**: Квадрат.
- **36**: Заливка.
- **37**: Тонкая рамка шириной 1.
- **38**: Готово.
- **40**: Перевод долей в пиксели; `*points` принимает любое число точек.
- **41**: Описание.
- **42**: Умножаем координаты на размер.

### Флажок, мина, крест


```python
 44      def _with_flag(self, image):
 45          width = max(1, self.size // 15)
 46          pygame.draw.line(image, self.theme.BLACK,
 47                           *self._points((0.56, 0.22), (0.56, 0.76)), width)
 48          pygame.draw.polygon(image, self.theme.FLAG, self._points(
 49              (0.58, 0.20), (0.22, 0.34), (0.58, 0.50)))
 50          pygame.draw.line(image, self.theme.BLACK,
 51                           *self._points((0.30, 0.78), (0.76, 0.78)), 2 * width)
 52          return image
 53
 54      def _with_mine(self, image):
 55          width = max(1, self.size // 15)
 56          centre = self._points((0.5, 0.5))[0]
 57          for start, end in (((0.5, 0.16), (0.5, 0.84)), ((0.16, 0.5), (0.84, 0.5)),
 58                             ((0.26, 0.26), (0.74, 0.74)), ((0.26, 0.74), (0.74, 0.26))):
 59              pygame.draw.line(image, self.theme.BLACK,
 60                               *self._points(start, end), width)
 61          pygame.draw.circle(image, self.theme.BLACK, centre, self.size * 0.24)
 62          pygame.draw.circle(image, self.theme.LIGHT,
 63                             self._points((0.42, 0.42))[0], self.size * 0.06)
 64          return image
 65
 66      def _with_cross(self, image):
 67          width = max(2, self.size // 12)
 68          for start, end in (((0.18, 0.18), (0.82, 0.82)), ((0.18, 0.82), (0.82, 0.18))):
 69              pygame.draw.line(image, self.theme.BLACK,
 70                               *self._points(start, end), width)
 71          return image
```

- **44**: Нарисовать флажок.
- **45**: Толщина линии.
- **46**: Древко:
- **47**: вертикальная линия.
- **48**: Полотнище: красный треугольник
- **49**: по трём точкам.
- **50**: Основание
- **51**: вдвое толще.
- **52**: Возвращаем картинку.
- **54**: Нарисовать мину.
- **55**: Толщина.
- **56**: Центр.
- **57**: Четыре луча: вертикаль, горизонталь
- **58**: и две диагонали.
- **59**: Рисуем линию
- **60**: по пересчитанным точкам.
- **61**: Чёрный шар.
- **62**: Белый блик
- **63**: левее и выше центра.
- **64**: Готово.
- **66**: Нарисовать крест.
- **67**: Толщина.
- **68**: Две диагонали.
- **69**: Линия
- **70**: по точкам.
- **71**: Готово.

## 5.19. view/panel_painter.py: панель

[Открыть на GitHub](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/view/panel_painter.py)

### Счётчики


```python
  1  """Панель: счётчик мин, смайлик и таймер."""
  2  import pygame
  3
  4
  5  class PanelPainter:
  6      DIGIT_WIDTH, DIGIT_HEIGHT, THICKNESS = 18, 34, 4
  7      MARGIN = 6
  8      # сегменты: верх, правые, низ, левые, середина
  9      SEGMENTS = {
 10          "0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc",
 11          "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abfgcd",
 12          "-": "g",
 13      }
 14
 15      def __init__(self, theme):
 16          self.theme = theme
 17
 18      def draw_counter(self, surface, value: int, left: int, top: int) -> None:
 19          text = f"{max(-99, min(value, 999)):03d}"
 20          step = self.DIGIT_WIDTH + 2
 21          pygame.draw.rect(surface, self.theme.BLACK, (
 22              left, top, len(text) * step + 2, self.DIGIT_HEIGHT + 4))
 23          for index, sign in enumerate(text):
 24              self._digit(surface, sign, left + 2 + index * step, top + 2)
 25
 26      def counter_width(self) -> int:
 27          return 3 * (self.DIGIT_WIDTH + 2) + 2
```

- **1**: Описание.
- **2**: pygame.
- **5**: Класс панели.
- **6**: Ширина, высота цифры и толщина сегмента.
- **7**: Отступ смайлика.
- **8**: Комментарий о полосках цифры. Точнее так: a верх, b и c правые, d низ, e и f левые, g середина.
- **9**: Словарь «знак → горящие сегменты».
- **10**: Цифры 0–4.
- **11**: Цифры 5–9.
- **12**: Минус это только середина.
- **13**: Конец словаря.
- **15**: Конструктор.
- **16**: Тема.
- **18**: Нарисовать трёхзначный счётчик.
- **19**: Ограничиваем −99…999 и дополняем нулями до 3 знаков.
- **20**: Шаг между цифрами.
- **21**: Чёрное табло:
- **22**: его размеры.
- **23**: Перебираем знаки.
- **24**: Рисуем каждый.
- **26**: Ширина табло.
- **27**: Три цифры и рамка.

### Смайлик


```python
 29      def draw_smiley(self, surface, rect: tuple, won: bool, lost: bool) -> None:
 30          area = pygame.Rect(rect)
 31          pygame.draw.rect(surface, self.theme.FACE, area)
 32          pygame.draw.lines(surface, self.theme.LIGHT, False,
 33                            (area.bottomleft, area.topleft, area.topright), 3)
 34          pygame.draw.lines(surface, self.theme.DARK, False,
 35                            (area.bottomleft, area.bottomright, area.topright), 3)
 36          black = self.theme.BLACK
 37          cx, cy = area.center
 38          radius = area.width // 2 - self.MARGIN
 39          pygame.draw.circle(surface, self.theme.SMILEY, area.center, radius)
 40          pygame.draw.circle(surface, black, area.center, radius, 1)
 41          for x in (cx - radius // 3, cx + radius // 3):
 42              y = cy - radius // 4
 43              if lost:
 44                  pygame.draw.line(surface, black, (x - 3, y - 3), (x + 3, y + 3), 2)
 45                  pygame.draw.line(surface, black, (x - 3, y + 3), (x + 3, y - 3), 2)
 46              elif won:
 47                  pygame.draw.circle(surface, black, (x, y), 4)
 48              else:
 49                  pygame.draw.circle(surface, black, (x, y), 2)
 50          if won:  # очки
 51              y = cy - radius // 4
 52              pygame.draw.line(surface, black, (cx - radius + 2, y),
 53                               (cx + radius - 2, y), 2)
 54          mouth_y = cy + radius // 3
 55          half = radius // 2
 56          middle = mouth_y - 4 if lost else mouth_y + 4
 57          pygame.draw.lines(surface, black, False, (
 58              (cx - half, mouth_y), (cx, middle), (cx + half, mouth_y)), 2)
```

- **29**: Нарисовать смайлик.
- **30**: Прямоугольник кнопки.
- **31**: Серый фон.
- **32**: Светлые линии
- **33**: сверху и слева (объём).
- **34**: Тёмные
- **35**: снизу и справа.
- **36**: Короткое имя цвета.
- **37**: Центр.
- **38**: Радиус лица.
- **39**: Жёлтый круг.
- **40**: Чёрный контур.
- **41**: Два глаза, слева и справа.
- **42**: Высота глаз.
- **43**: Проигрыш?
- **44**: Крестик:
- **45**: две линии.
- **46**: Победа?
- **47**: Большие тёмные круги.
- **48**: Обычная игра.
- **49**: Маленькие точки.
- **50**: При победе
- **51**: высота дужки очков,
- **52**: линия через лицо
- **53**: до другого края.
- **54**: Высота рта.
- **55**: Половина его ширины.
- **56**: Середина рта: вверх при проигрыше (грусть), вниз иначе (улыбка).
- **57**: Ломаная линия
- **58**: из трёх точек.

### Семисегментная цифра


```python
 60      def _digit(self, surface, sign: str, x: int, y: int) -> None:
 61          w, h, t = self.DIGIT_WIDTH, self.DIGIT_HEIGHT, self.THICKNESS
 62          half = h // 2
 63          bars = {
 64              "a": (x + t, y, w - 2 * t, t), "d": (x + t, y + h - t, w - 2 * t, t),
 65              "g": (x + t, y + half - t // 2, w - 2 * t, t),
 66              "f": (x, y + t // 2, t, half - t), "b": (x + w - t, y + t // 2, t, half - t),
 67              "e": (x, y + half + t // 2, t, half - t),
 68              "c": (x + w - t, y + half + t // 2, t, half - t),
 69          }
 70          for name, bar in bars.items():
 71              lit = name in self.SEGMENTS[sign]
 72              color = self.theme.DIGIT_ON if lit else self.theme.DIGIT_OFF
 73              pygame.draw.rect(surface, color, bar)
```

- **60**: Нарисовать один знак.
- **61**: Короткие имена размеров.
- **62**: Половина высоты.
- **63**: Словарь прямоугольников семи полосок.
- **64**: a (верх) и d (низ).
- **65**: g (середина).
- **66**: f и b (верхние боковые).
- **67**: e (нижняя левая).
- **68**: c (нижняя правая).
- **69**: Конец словаря.
- **70**: Для каждой полоски:
- **71**: горит ли она в этом знаке.
- **72**: Выбираем цвет.
- **73**: Рисуем прямоугольник.

## 5.20. requirements.txt: зависимости игры

[Открыть на GitHub](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/requirements.txt)


```text
  1  pygame
```

- **1**: Нужна библиотека pygame (версия не закреплена).

## 5.21. requirements-dev.txt: зависимости тестов

[Открыть на GitHub](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/requirements-dev.txt)


```text
  1  -r requirements.txt
  2  pytest
```

- **1**: Сначала всё из основного файла.
- **2**: Плюс pytest.

## 5.22. pytest.ini: настройки тестов

[Открыть на GitHub](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/pytest.ini)


```ini
  1  [pytest]
  2  pythonpath = .
  3  testpaths = tests
```

- **1**: Раздел pytest.
- **2**: Корень проекта в путях импорта.
- **3**: Искать тесты в папке tests.

## 5.23. .gitignore: что не попадает в Git

[Открыть на GitHub](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/.gitignore)


```text
  1  .idea/
  2  .vscode/
  3  __pycache__/
  4  *.py[cod]
  5  .venv/
  6  venv/
  7  env/
  8  .DS_Store
  9  .gigacode/plans/
 10  minesweeper_highscore.json
 11  minesweeper_config.json
 12  *~
```

- **1**: Настройки PyCharm.
- **2**: Настройки VS Code.
- **3**: Кэш Python.
- **4**: Скомпилированные файлы.
- **5**: Виртуальное окружение.
- **6**: То же под другим именем.
- **7**: И ещё вариант.
- **8**: Служебный файл macOS.
- **9**: Локальные планы агентов.
- **10**: Будущий файл рекордов.
- **11**: Личные настройки игры.
- **12**: Резервные копии редакторов.

## 5.24. .github/workflows/ci.yml: автопроверка на GitHub

[Открыть на GitHub](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/.github/workflows/ci.yml)


```yaml
  1  name: CI
  2
  3  on:
  4    push:
  5      branches: [main]
  6    pull_request:
  7
  8  permissions:
  9    contents: read
 10
 11  jobs:
 12    test:
 13      runs-on: ubuntu-latest
 14      timeout-minutes: 10
 15      env:
 16        SDL_VIDEODRIVER: dummy
 17        SDL_AUDIODRIVER: dummy
 18      steps:
 19        - uses: actions/checkout@v4
 20        - uses: actions/setup-python@v5
 21          with:
 22            python-version: "3.12"
 23            cache: pip
 24            cache-dependency-path: requirements*.txt
 25        - name: Install dependencies
 26          run: pip install -r requirements-dev.txt ruff
 27        - name: Lint (критичные ошибки)
 28          run: ruff check --select E9,F63,F7,F82 .
 29        - name: Tests
 30          run: pytest -v
```

- **1**: Имя процесса.
- **3**: Когда запускать.
- **4**: При отправке
- **5**: в ветку main.
- **6**: И для каждого pull request.
- **8**: Права процесса.
- **9**: Только чтение репозитория.
- **11**: Список заданий.
- **12**: Задание `test`.
- **13**: На виртуальной Ubuntu.
- **14**: Не дольше 10 минут.
- **15**: Переменные окружения.
- **16**: Видео-заглушка: окно не нужно.
- **17**: Звук-заглушка.
- **18**: Шаги.
- **19**: Скачать код.
- **20**: Установить Python:
- **21**: параметры,
- **22**: версия 3.12.
- **23**: Кэшировать пакеты pip.
- **24**: Обновлять кэш при изменении requirements.
- **25**: Шаг установки.
- **26**: Зависимости и линтер ruff.
- **27**: Шаг проверки.
- **28**: Только критичные ошибки (синтаксис, неизвестные имена).
- **29**: Шаг тестов.
- **30**: Подробный запуск pytest.

## 5.25. minesweeper_i18n.json: переводы

[Открыть на GitHub](https://github.com/rprivalov/MineSweeper/blob/686925a5a53d7547a0898aa3ad62b2ce4ac69c0b/minesweeper_i18n.json)

### Английский


```json
  1  {
  2    "en": {
  3      "title": "Settings", "level": "Level", "beginner": "Beginner", "intermediate": "Intermediate",
  4      "expert": "Expert", "custom": "Custom", "cell_size": "Cell size", "width": "Width",
  5      "height": "Height", "mines": "Mines", "chord": "Chord", "chord_left": "Left click",
  6      "chord_both": "Left + right", "language": "Language", "start": "Start game",
  7      "hint": "Up/Down select, Left/Right change, Shift x10, Enter start, Esc quit"
  8    },
```

- **1**: Начало общего словаря.
- **2**: Раздел языка `en`.
- **3**: Заголовок окна настроек, название строки уровня, два уровня.
- **4**: Ещё уровни, размер клетки, ширина.
- **5**: Высота, мины, аккорд, вариант ЛКМ.
- **6**: Вариант двух кнопок, язык, старт.
- **7**: Подсказка по клавишам.
- **8**: Конец раздела.

### Остальные языки

Ключи те же, что в английском разделе, и в том же порядке.

```json
  9    "ru": {
 10      "title": "Настройки", "level": "Уровень", "beginner": "Новичок", "intermediate": "Любитель",
 11      "expert": "Эксперт", "custom": "Свой", "cell_size": "Размер клетки", "width": "Ширина",
 12      "height": "Высота", "mines": "Мины", "chord": "Аккорд", "chord_left": "ЛКМ",
 13      "chord_both": "ЛКМ + ПКМ", "language": "Язык", "start": "Начать игру",
 14      "hint": "Вверх/вниз выбор, влево/вправо изменить, Shift x10, Enter старт, Esc выход"
 15    },
 16    "fr": {
 17      "title": "Paramètres", "level": "Niveau", "beginner": "Débutant", "intermediate": "Intermédiaire",
 18      "expert": "Expert", "custom": "Personnalisé", "cell_size": "Taille de case", "width": "Largeur",
 19      "height": "Hauteur", "mines": "Mines", "chord": "Accord", "chord_left": "Clic gauche",
 20      "chord_both": "Gauche + droit", "language": "Langue", "start": "Jouer",
 21      "hint": "Haut/bas choisir, gauche/droite modifier, Shift x10, Entrée jouer, Échap quitter"
 22    },
 23    "de": {
 24      "title": "Einstellungen", "level": "Stufe", "beginner": "Anfänger", "intermediate": "Fortgeschritten",
 25      "expert": "Experte", "custom": "Benutzerdefiniert", "cell_size": "Feldgröße", "width": "Breite",
 26      "height": "Höhe", "mines": "Minen", "chord": "Akkord", "chord_left": "Linksklick",
 27      "chord_both": "Links + rechts", "language": "Sprache", "start": "Spiel starten",
 28      "hint": "Hoch/Runter wählen, Links/Rechts ändern, Shift x10, Enter Start, Esc Ende"
 29    },
 30    "es": {
 31      "title": "Ajustes", "level": "Nivel", "beginner": "Principiante", "intermediate": "Intermedio",
 32      "expert": "Experto", "custom": "Personalizado", "cell_size": "Tamaño de casilla", "width": "Ancho",
 33      "height": "Alto", "mines": "Minas", "chord": "Acorde", "chord_left": "Clic izquierdo",
 34      "chord_both": "Izquierdo + derecho", "language": "Idioma", "start": "Jugar",
 35      "hint": "Arriba/abajo elegir, izq./der. cambiar, Shift x10, Intro jugar, Esc salir"
 36    },
 37    "it": {
 38      "title": "Impostazioni", "level": "Livello", "beginner": "Principiante", "intermediate": "Intermedio",
 39      "expert": "Esperto", "custom": "Personalizzato", "cell_size": "Dimensione cella", "width": "Larghezza",
 40      "height": "Altezza", "mines": "Mine", "chord": "Accordo", "chord_left": "Clic sinistro",
 41      "chord_both": "Sinistro + destro", "language": "Lingua", "start": "Inizia",
 42      "hint": "Su/giù scegli, sinistra/destra cambia, Shift x10, Invio inizia, Esc esci"
 43    }
 44  }
```

- **9**: Русский раздел.
- **10–14**: Русские надписи построчно: заголовок и уровни; уровни и размеры; поле и аккорд; язык и старт; подсказка.
- **15**: Конец раздела.
- **16**: Французский раздел.
- **17–21**: Французские надписи в том же порядке.
- **22**: Конец раздела.
- **23**: Немецкий раздел.
- **24–28**: Немецкие надписи в том же порядке.
- **29**: Конец раздела.
- **30**: Испанский раздел.
- **31–35**: Испанские надписи в том же порядке.
- **36**: Конец раздела.
- **37**: Итальянский раздел.
- **38–42**: Итальянские надписи в том же порядке.
- **43**: Конец раздела.
- **44**: Конец файла.

# 6. Тесты и служебные файлы

Тестовые файлы построчно не разбирались: по запросу разобран код программы. Тест устроен так: создать объект, выполнить действие, проверить результат через `assert`. `tmp_path` даёт временную папку, поэтому ваши настройки не затрагиваются.

| Файл | Что проверяет |
|---|---|
| test_board.py, test_game.py | мины, открытие, аккорд, победа, таймер |
| test_game_controller.py | клавиши и мышь в игре |
| test_controllers.py | меню |
| test_app.py | переключение экранов |
| test_settings.py, test_settings_store.py | настройки и файл |
| test_screen_limits.py, test_display_scale.py, test_board_layout.py | размеры и координаты |
| test_translator.py, test_version.py | переводы и версия |

Пробелы в покрытии: щелчки мышью в меню и главный цикл `_loop`.

Файлы `AGENTS.md`, `GIGACODE.md`, `.gigacode/`, `.agents/` это инструкции ИИ-агентам, `docs/` и README это документация, `themes/` это эскизы. В работу игры они не входят.

## С чего начать новичку

1. `model/board.py`: всё про поле, без графики.
2. `model/game.py`: состояния партии.
3. `controller/app.py`: как всё связано.
4. `controller/game_controller.py`: события.
5. `view/`: рисование.

Упражнение: добавьте `print(event)` первой строкой в `App.dispatch`, запустите игру и посмотрите, какие события приходят. Затем удалите строку.

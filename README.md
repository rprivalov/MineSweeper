# MineSweeper

Minesweeper in Python and pygame.

[Русская версия](README.ru.md)

Version: 0.2

## Features

- Settings screen shown at start
- Levels: Beginner, Intermediate, Expert, Custom
- Mouse and keyboard controls, two chord modes
- Mine counter, smiley button and timer
- Game results: time, 3BV, 3BV/s and efficiency
- Best time records for the standard levels
- Automatic field scaling to fit the screen
- Themes: classic Windows and flat dark (default); for now the map theme changes only the
  settings screen
- Interface languages: English, Russian, French, German, Spanish, Italian

## Run

```
pip install -r requirements.txt
python minesweeper.py
```

Python 3.12 and pygame are required. For tests: `pip install -r requirements-dev.txt`, then `pytest`.

## Game rules

- The field is divided into cells, some of them contain mines. Open all cells without mines to win.
  Flags are not required.
- A number shows how many of the neighbouring cells (up to eight) contain mines.
- Opening an empty cell opens the whole connected empty area together with the numbers on its border.
- Mines are placed before the game starts, so the first move can hit a mine.
- Opening a mine loses the game: all mines are shown and wrong flags are crossed out.
- On a win all mines get flags.
- Chord: if the number of flags around an open number equals the number, all other neighbours
  are opened. A wrong flag means a mine gets opened. With a different number of flags nothing happens.
- The counter on the left is mines minus flags and can be negative. The timer starts with the first
  opened cell and stops at 999.
- After a win or a loss, the smiley or Space starts a new game.

## Results and records

- 3BV is the minimum number of left clicks needed to solve the field without flags: the number of
  empty areas plus the numbered cells that do not touch any of them.
- Every open, flag and chord is a click, even without any effect. A two-button chord is one click.
  Arrows, mouse movement and the smiley are not counted.
- 3BV/s is 3BV divided by the time. Efficiency is 3BV divided by clicks, in percent; with chords it
  can exceed 100 %.
- After the game a window over the field shows time, 3BV, 3BV/s and efficiency. After a loss the last
  two are dashes. Click the field or press Enter to hide it.
- A record is a win on Beginner, Intermediate or Expert with a strictly better time.

## Controls

### Settings screen

| Action | Control |
|---|---|
| Select a row | Up / Down |
| Change a value | Left / Right (Shift: step x10), or click the arrows |
| Start the game | Enter or the Start button |
| Quit | Esc |

### Game

| Action | Mouse | Keyboard |
|---|---|---|
| Select a cell | pointer | arrows |
| Open | left click | Enter |
| Set or remove a flag | right click | Space |
| Chord | left click on a number | Enter on a number |
| New game (after the game is over) | smiley | Space |
| Hide the results window | click on the field | Enter |
| Back to settings | | Esc |

In the "Left + right" chord mode, hold both buttons on a number and release. This mode needs a mouse
with two separate buttons.

### Chord with Microsoft Arc

Microsoft Arc has a single touch surface instead of two separate buttons and does not send left and
right clicks at the same time, so the "Left + right" mode does not work with it.

- Choose the "Left click" chord mode in the settings: one click on a number makes a chord.
- Or move to the number and press Enter. This works in both modes.
- To set a flag, click the right side with one finger and lift the other one from the left side,
  otherwise the click may be taken as a left click.

## Configuration

Settings are saved to `minesweeper_config.json` next to `minesweeper.py`.

| Setting | Key | Default | Values |
|---|---|---|---|
| Level | `level` | `beginner` | `beginner`, `intermediate`, `expert`, `custom` |
| Cell size | `cell_size` | 30 | 15–90, step 5 |
| Width | `width` | 9 | 1–100, Custom only |
| Height | `height` | 9 | 1–100, Custom only |
| Mines | `mines` | 10 | 1 to width × height − 1, Custom only |
| Chord | `chord` | `left` | `left`, `both` |
| Theme | `theme` | `dark` | `classic`, `dark`, `map` |
| Language | `language` | `en` | `en`, `ru`, `fr`, `de`, `es`, `it` |

| Level | Field | Mines |
|---|---|---|
| Beginner | 9×9 | 10 |
| Intermediate | 16×16 | 40 |
| Expert | 30×16 | 99 |

Width and height are also limited by what fits the screen at cell size 15. There is no scrolling.
When a game starts, a small field is enlarged to the size of the settings window and a field that
does not fit the screen is shrunk. The saved cell size does not change.

The theme changes the settings screen, the field, the panel and the results window. With `map`
the game field still looks classic. A theme already saved in the settings file is kept.

Records are saved to `minesweeper_highscore.json` next to `minesweeper.py`. Delete the file to reset
them.

## Project structure

```
minesweeper.py          entry point and version
minesweeper_i18n.json   translations
model/                  settings, board, game state, results, records, geometry (no pygame)
view/                   drawing of the screens
controller/             application loop, keyboard and mouse
tests/                  pytest tests
themes/                 design mockups for future themes
docs/                   rules, agent roles, task log
```

Full requirements (in Russian): [docs/RULES.md](docs/RULES.md). License: [MIT](LICENSE.md).

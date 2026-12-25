# 🎲 Dice Rolling Simulator

A modern, GUI-based **two-player Ludo-style board game** built with Python and Tkinter (BCA Semester 1 Project — Creative Techno College, Angul).

## Features

- **Modern Card UI** with a dark slate header, soft light theme, and `Segoe UI` typography
- **35-Box Game Board** (`START` → `1`–`33` → `END`, 0-indexed `0`–`34`) with alternating pastel tiles
- **Round Player Tokens** (`P1` red, `P2` blue) that sit side-by-side when sharing the same box
- **Animated 3D-Style Dice** drawn on a Tkinter `Canvas` with colored pips and a rolling animation
- **Game Rules:**
  - Players start off the board and must roll a **6** to enter `START`
  - Rolling a **6** grants an **extra turn**
  - Players must roll the **exact number** needed to land on `END` (34)
- **Live Status Banner** explaining every roll, extra turn, overshoot, and winner summary
- **Player Name Customization** (press `Enter` or click **Save Names**)
- **Score & Roll Counter Cards** for both players
- **Read-Only Scrollable Roll History**
- **Click Sound Effect** (`click.wav`) with safe cross-platform fallback (`winsound` is optional)
- **Confetti Celebration** on win

## Project Files

| File | Description |
| :--- | :--- |
| `Dice_Rolling_simulator.py` | Main Python Tkinter application |
| `click.wav` | Button click sound effect |
| `Dice_synopsis.pdf` | Project synopsis |
| `Project Report.docx` / `Project Report.pdf` | Full project report |
| `Dice Rolling Simulator Presentation.pptx` | Project presentation slides |

## Requirements

- **Python 3.x** (uses only built-in modules: `tkinter`, `random`, `os`, and optional `winsound` on Windows)
- No external `pip` packages required

## How to Run

Open a terminal in this folder and run:

```bash
python Dice_Rolling_simulator.py
```

If Windows uses the Python Launcher:

```bash
py Dice_Rolling_simulator.py
```

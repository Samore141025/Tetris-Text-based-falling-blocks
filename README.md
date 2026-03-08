# 🧱 Pro Terminal Tetris (Python Edition)

Welcome to the ultimate Tetris experience for the terminal! This is a production-ready, feature-complete Tetris clone built in Python using only the `curses` library. 

Featuring a **Neon Retro Aesthetic**, **Super Rotation System (SRS)**, and **Zero-Flicker Rendering**, this game is designed to look and feel premium in any terminal.

## 🚀 Quick Start
1.  **Windows**: Install `windows-curses` (required for curses to work on Windows):
    ```bash
    pip install windows-curses
    ```
2.  **Run the game**:
    ```bash
    python tetris.py
    ```
3.  **Terminal Requirements**: For the best experience, use a modern terminal (like Windows Terminal or Alacritty) and ensure your window is at least **65 columns wide and 28 rows high**.

## 🎨 Visual Showcases
- **Neon 256-Color Palette**: Dynamic color randomization for an ever-changing experience.
- **Unified Sidebar**: All your stats (Score, Lines, Level), *Next Piece*, and *Hold Piece* in one clean sidebar.
- **Level Progress**: Track your way to the next level with a visual progress bar.
- **Zero-Flicker**: Advanced double-buffering and static UI caching.

## 🎮 Controls
| Key | Action |
| :--- | :--- |
| **W / ↑** | Rotate Right (CW) |
| **X / ↓** | Rotate Left (CCW) |
| **A / ←** | Move Left |
| **D / →** | Move Right |
| **S / ↓** | Soft Drop (Faster fall) |
| **SPACE** | Hard Drop (Instant bottom) |
| **C** | Hold Piece |
| **P** | Pause Game |
| **R** | Restart Game |
| **Q / ESC** | Quit Game |

## ✨ Professional Features
- **SRS (Super Rotation System)**: Accurate wall kicks for expert-level maneuvers.
- **7-Bag Randomizer**: Fair piece distribution ensures no unfair streaks.
- **Ghost Piece**: Visualization of exactly where your piece will land.
- **DAS (Delayed Auto Shift)**: Smooth and responsive piece movement.
- **Progressive Difficulty**: Speed increases naturally every 10 lines.
- **Persistent High Scores**: Challenges yourself against your own records.

## 🛠 Technical Specs
- **Engine**: Python 3.x + `curses`
- **Grid**: 10x20 visible + 2 hidden rows (Standard Guideline compliance).
- **FPS**: 60FPS tick rate for minimal input lag.
- **Cross-Platform**: Windows (with `windows-curses`), Linux, and macOS.

## 📄 License
This project is licensed under the **MIT License**. Check the `LICENSE` file for details.

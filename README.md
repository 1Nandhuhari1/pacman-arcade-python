# Pacman Arcade Game (Python)

A complete retro Pacman arcade game implemented in Python using Tkinter canvas vector rendering with multi-agent Ghost AI, dynamic difficulty scaling, multiple maze layouts, and optional Google Cloud Platform (Firestore & Cloud Storage) leaderboard telemetry.

## Quick Start
To launch the game immediately (no external libraries required for offline play):
```bash
python pacman.py
```

## Features
- **Authentic Arcade Mechanics**: Smooth grid-aligned movement, dot eating, energizer power pellets, scared ghost combos.
- **Dynamic Difficulty**: Easy, Mid, and Hard settings adjusting agent speed and AI aggression.
- **Multiple Maze Maps**: 3 distinct labyrinth layouts selectable from the main menu.
- **Ghost AI**: Individualized pathfinding algorithms for Blinky (Red), Pinky (Pink), Inky (Cyan), and Clyde (Orange).
- **Leaderboard & Cloud Integration**: High score tracking with automatic offline fallback and Firestore cloud persistence.
- **Telemetry**: Game session stats logging to Google Cloud Storage.

## Documentation
See [PROJECT_DOCUMENTATION.md](PROJECT_DOCUMENTATION.md) for full project documentation including Abstract, SRS, System Flowcharts, Class Diagrams, and Verification logs.

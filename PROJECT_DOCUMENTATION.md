# Project Documentation: Pacman (Python Arcade Game)

---

## 1. Abstract
The **Pacman Python Arcade Game** is an interactive desktop revival of the classic 1980 Namco arcade title, developed using Python's standard graphical interface library (`tkinter`) and extended with optional Google Cloud Platform (Firestore and Cloud Storage) services. The game incorporates authentic retro arcade mechanics including 2D grid-based navigation, dot and power pellet consumption, multi-agent Ghost AI behaviors (Blinky, Pinky, Inky, and Clyde), ghost house release delays, frightened ghost consumption combos, multi-map level layouts, difficulty scaling, and high score/leaderboard persistence. 

This project demonstrates the application of object-oriented programming (OOP), discrete 2D grid collision detection, state machine design patterns for real-time game loops and autonomous agent decision-making, and hybrid cloud integration for distributed scorekeeping and game event telemetry.

---

## 2. Software Requirements Specification (SRS)

### 2.1 Purpose & Scope
This specification describes the functional and non-functional requirements for the Pacman Python project. The intended audience includes software evaluators, developers, and end-users. The system provides an offline arcade game playable via keyboard input on desktop environments, with cloud enhancements when network credentials are available.

### 2.2 Functional Requirements (FR)

| Req ID | Title | Description |
| :--- | :--- | :--- |
| **FR-01** | **Main Menu & Selection** | The system shall display a main menu enabling the player to select difficulties (1: Easy, 2: Mid, 3: Hard) and map layouts (4: Map 1, 5: Map 2, 6: Map 3) before starting the game with Spacebar. |
| **FR-02** | **Player Movement** | Pacman shall be controllable using Arrow keys or WASD keys. Movements shall adhere to 2D grid alignments and respect wall boundaries (`#`). |
| **FR-03** | **Tile Wrap-Around** | The system shall support tunnel wrap-around when Pacman or Ghosts cross the horizontal edges of designated tunnel corridors. |
| **FR-04** | **Dot & Power Pellet Scoring** | Eating standard dots (`.`) awards 10 points. Eating power pellets (`o`) awards 50 points and triggers the Frightened (`SCARED`) mode in active ghosts. |
| **FR-05** | **Ghost Agent AI** | The system shall manage four distinct ghost agents with individual AI behaviors: Chase targeting, Frightened wandering, and Ghost House exit timers. |
| **FR-06** | **Scared Ghost Combos** | When ghosts are in `SCARED` state, Pacman can eat them for bonus scores scaling exponentially (200, 400, 800, 1600 points per combo). |
| **FR-07** | **Life System & Game Over** | The player begins with 3 lives. Colliding with an active chasing ghost reduces lives by 1. Reaching 0 lives triggers Game Over. |
| **FR-08** | **Level Clear & Progression** | Consuming all dots and power pellets in a maze clears the level, advancing to the next level with increased difficulty/ghost aggression. |
| **FR-09** | **Leaderboard & Cloud Sync** | On Game Over, players with a score can submit a 5-character name to record their score in global Firestore leaderboards and view top ranking scores. |
| **FR-10** | **Telemetry Logging** | The game shall record game over telemetry (final score, level, death cause, timestamp) to Google Cloud Storage. |

### 2.3 Non-Functional Requirements (NFR)

- **Performance**: Game loop must run at a consistent 30 frames per second (FPS), rendering updates within 33ms tick windows.
- **Portability**: Core game logic must execute on any desktop OS (Windows, macOS, Linux) equipped with standard Python 3.8+.
- **Resilience**: The application must run without crashing even when Google Cloud credentials or network access are unavailable (graceful degradation).
- **Usability**: Responsive keyboard controls with immediate visual feedback, pause/resume capability, and clear on-screen HUD (Head-Up Display).

### 2.4 System & Hardware Constraints
- **Platform**: Windows 10/11, Linux, or macOS.
- **Runtime**: Python 3.8 to Python 3.13+.
- **Display**: Minimum screen resolution of 640x480 pixels.
- **Input**: Standard QWERTY Keyboard.

---

## 3. Libraries & Dependencies

### 3.1 Standard Python Libraries
The core game is built with zero mandatory third-party dependencies:
- **`tkinter`**: GUI window creation, canvas vector rendering, geometry calculation, keyboard event listeners, and timed event scheduling via `root.after()`.
- **`random`**: Pseudorandom number generation for scared ghost pathfinding and AI error-rate simulation.
- **`os` & `sys`**: File path resolution and system environment access.
- **`time`**: Epoch timestamp generation for game log telemetry.
- **`winsound`**: Windows native multimedia sound API for audio playback (optional, platform-specific).

### 3.2 Cloud Integration Libraries (Optional)
Used in `cloud_backend.py` for cloud-based persistence and telemetry:
- **`google-cloud-firestore`**: NoSQL document database client used to fetch global high scores and store top player leaderboard records.
- **`google-cloud-storage`**: Object storage bucket client used to upload game-over telemetry text logs.

---

## 4. System Architecture & Implementation Flow

### 4.1 System Architecture Diagram

```mermaid
graph TD
    User([User / Keyboard]) -->|Arrow / WASD / Space / Esc| GUI[Tkinter Canvas Engine]
    GUI --> GameLoop[Game Controller: Game.update]
    
    subgraph "Core Game Components"
        GameLoop --> PacmanEntity[Pacman Entity]
        GameLoop --> GhostAgents[Ghost Agents x4: Red, Pink, Cyan, Orange]
        GameLoop --> CollisionSystem[Collision & Dot Consumption]
        PacmanEntity --> MazeModel[Maze Layouts: 19x15 Grid]
        GhostAgents --> MazeModel
        CollisionSystem --> ScoreTracker[Score & Life Tracker]
    end

    subgraph "Cloud Backend Service (cloud_backend.py)"
        ScoreTracker -->|Save High Score & Leaderboard| Firestore[(Google Cloud Firestore)]
        ScoreTracker -->|Upload Game Over Log| GCS[(Google Cloud Storage)]
    end
```

### 4.2 Game Loop & State Flowchart

```mermaid
flowchart TD
    Start([Launch Game]) --> Init[Initialize Window & Canvas]
    Init --> StateMenu[State: MENU]
    StateMenu -->|Select Diff 1-3 / Map 4-6 & Press Space| InitLevel[Load Maze & Spawn Entities]
    InitLevel --> StateReady[State: READY 2000ms Delay]
    StateReady --> StatePlay[State: PLAY]
    
    StatePlay --> InputCheck[Check User Direction Input]
    InputCheck --> MovePacman[Move Pacman & Animate Mouth]
    MovePacman --> GhostAI[Calculate Ghost Targets & Move Ghosts]
    GhostAI --> CollisionCheck{Check Collisions}
    
    CollisionCheck -->|Eat Dot / Power Pellet| UpdateScore[Add Score & Check Scared Mode]
    UpdateScore --> ClearedCheck{All Dots Cleared?}
    ClearedCheck -->|Yes| StateWin[State: WIN - Press Space for Next Lvl]
    StateWin -->|Space| InitLevel
    
    CollisionCheck -->|Ghost Contact & Scared| EatGhost[Add Combo Score & Reset Ghost]
    CollisionCheck -->|Ghost Contact & Chasing| LoseLife[Decrement Life]
    
    LoseLife --> LivesLeft{Lives > 0?}
    LivesLeft -->|Yes| StateReady
    LivesLeft -->|No| GameOver[Trigger Game Over Sound & Cloud Log]
    
    GameOver --> NameEntry{Score > 0?}
    NameEntry -->|Yes| StateEnterName[State: ENTER_NAME 5-Char Input]
    NameEntry -->|No| StateOver[State: OVER]
    StateEnterName -->|Enter| ShowLeaderboard[State: LEADERBOARD Top 5]
    ShowLeaderboard -->|Space| StateMenu
    StateOver -->|Space| StateMenu
```

### 4.3 Ghost AI Architecture
Each of the 4 ghosts implements a distinctive targeting behavior matching classic arcade heuristics:
1. **Red Ghost (Blinky / `idx = 0`)**: Aggressive direct chaser; sets target directly to Pacman's current grid coordinates `(tx, ty)`.
2. **Pink Ghost (Pinky / `idx = 1`)**: Ambush hunter; targets 4 tiles ahead of Pacman's current facing direction `(tx + 4*dx, ty + 4*dy)`.
3. **Cyan Ghost (Inky / `idx = 2`)**: Flanker; calculates a vector offset doubling the vector difference between Blinky and Pacman.
4. **Orange Ghost (Clyde / `idx = 3`)**: Feigns cowardice; chases Pacman when distance > 8 tiles, but retreats to the bottom-left corner when in close proximity.
5. **Scared State**: Reverses direction, reduces movement speed, and makes pseudorandom turns at intersections.

---

## 5. Controls & How to Run

### 5.1 Controls Guide
- **Arrow Keys / W, A, S, D**: Change Pacman movement direction (buffered turn system).
- **P**: Pause / Resume gameplay.
- **M**: Return to Main Menu.
- **1, 2, 3 (In Menu)**: Change Difficulty (1: Easy, 2: Mid, 3: Hard).
- **4, 5, 6 (In Menu)**: Switch Maze Layout (Map 1, Map 2, Map 3).
- **Spacebar**: Start Game / Advance from Ready, Win, or Game Over screen.
- **Escape**: Exit game application.

### 5.2 Running the Game Locally
```bash
# Clone or extract project directory
cd "pytho mini project"

# Run the game using Python 3
python pacman.py
```

### 5.3 Setting up Optional Cloud Backend (GCP)
If global leaderboard and cloud storage logging are desired:
1. Install client libraries:
   ```bash
   pip install google-cloud-firestore google-cloud-storage
   ```
2. Authenticate using Application Default Credentials (ADC):
   ```bash
   gcloud auth application-default login
   ```
3. Set your GCP project ID in `cloud_backend.py`.

---

## 6. Software Quality Assurance & Bug Report (Task 1 Findings)

During Task 1 quality assurance and automated integration testing, the following defects were detected in the codebase and assigned for resolution:

| Bug ID | Severity | File & Location | Description & Impact | Resolution & Verification | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **BUG-01** | **CRITICAL** | `cloud_backend.py` / `pacman.py:L472` | **AttributeError on Leaderboard Submission**: `pacman.py` invokes `cloud_backend.save_score_to_leaderboard(name, score)`, but this function was not defined in `cloud_backend.py`. Game crashed on Enter key press after Game Over. | Implemented `save_score_to_leaderboard(name, score)` with safe fallback handling when `db` is `None`. Verified via test suite. | **FIXED & VERIFIED** |
| **BUG-02** | **CRITICAL** | `cloud_backend.py` / `pacman.py:L489` | **AttributeError on Leaderboard Display**: `pacman.py` invokes `cloud_backend.get_top_scores()`, but this function was not defined in `cloud_backend.py`. Game crashed when transitioning to Leaderboard view. | Implemented `get_top_scores()` returning sorted top scores from Firestore or local fallback. Verified via test suite. | **FIXED & VERIFIED** |
| **BUG-03** | **HIGH** | `pacman.py:L378` | **Grid Misalignment & Wall Clipping in Hard Mode**: Hard difficulty set `SPEED = 5`. Because `TILE_SIZE = 24` is not divisible by 5, `is_aligned()` failed in 4 out of 5 tiles, making turns unresponsive and causing Pacman to clip through walls. | Changed Hard mode `SPEED` to 6, which divides `TILE_SIZE = 24` evenly (24 // 6 = 4 ticks/tile). Verified via grid alignment test. | **FIXED & VERIFIED** |
| **BUG-04** | **MEDIUM** | `pacman.py:L518` | **High Score Cloud Synchronization Omission**: `pacman.py` never called `cloud_backend.save_high_score(self.score)` when the player set a new high score, leaving the Firestore global record out of sync. | Added call to `cloud_backend.save_high_score()` both upon achieving higher score and on game over. | **FIXED & VERIFIED** |
| **BUG-05** | **LOW** | `pacman.py:L108` | **Map 3 Ghost House Side Wall Gap**: Map 3 layout left columns 8 and 10 open into the ghost house without `#` partition walls, allowing Pacman and Ghosts to bypass the door (`-`). | Added wall partitions `#` flanking the ghost house in Map 3 layout row 7 (`    #...# #...#    `). | **FIXED & VERIFIED** |
| **BUG-06** | **LOW** | `pacman.py:L5` | **Cross-Platform Audio Crash**: Unconditional `import winsound` causes immediate `ImportError` on Linux/macOS. | Wrapped in `try...except ImportError` block for graceful cross-platform execution. | **FIXED & VERIFIED** |

---
*Documentation compiled for Pacman Python Mini Project.*

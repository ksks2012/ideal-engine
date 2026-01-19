# Basketball Tactics Editor + Simulator

A professional basketball tactics editor and simulator built with Pygame, featuring NBA-standard court dimensions, multi-stage play design, and intuitive workflow separation.

## Features

### Core Functionality

- **Three Distinct Modes**:
  - **EDIT Mode**: Draw tactical arrows without moving players (drawing-only workflow)
  - **MOVE Mode**: Reposition players, arrows, and basketball (editing positions)
  - **PLAY Mode**: Simulate tactics execution with AI-driven player movement

- **NBA-Standard Court**: Accurate court dimensions (28.65m × 15.24m / 94ft × 50ft)
  - Precise three-point line (7.24m arc, 6.70m corners)
  - Official paint area (4.9m × 5.8m)
  - Regulation free throw line (4.57m from baseline)

- **Basketball Possession System**:
  - Interactive ball with possession tracking
  - Visual indicator on player when holding ball
  - Right-click to give/take ball from players
  - Ball automatically follows player during movement

- **Multi-Stage System**:
  - Design sequential plays with multiple stages
  - Capture complete state (positions, arrows, ball possession)
  - Navigate between stages with keyboard shortcuts
  - Stage-aware save/load functionality

- **Three Arrow Types with Visual Distinction**:
  - **Move Arrow** (Type 1): Green with triangular head for player movement
  - **Pass Arrow** (Type 2): Yellow with triangular head for ball passes
  - **Screen Arrow** (Type 3): Orange with T-shaped head for screen plays

- **10-Player System**:
  - 5 offensive players (red team)
  - 5 defensive players (blue team)
  - Team colors persist correctly after save/load

- **Save/Load System**: Complete JSON-based storage
  - Player positions and attributes
  - All arrow types and paths
  - Basketball position and possession
  - Multi-stage sequences
  - Strategy tags and descriptions

- **Player Manager Integration**: Player attributes influence simulation
  - 6 core attributes (3PT, 2PT, Speed, Defense, Pass, Dribble)
  - Attributes affect shooting probability and turnover rates
  - Data-driven simulation outcomes

- **UI Panels**:
  - Left panel: Strategy tags and play information
  - Right panel: Real-time statistics (score, pace, turnovers, FG%)

## Installation

1. Activate the virtual environment:
```bash
source ../rt-sandbox/bin/activate
```

2. Install the package:
```bash
pip install .
```

## Usage

### Running the Editor

```bash
python -m basketball_tactics.main
```

Or using the installed command:
```bash
basketball-tactics
```

### Controls

#### Mode Switching
- `E`: Switch to EDIT mode (draw arrows only)
- `M`: Switch to MOVE mode (reposition objects)
- `P`: Switch to PLAY mode (simulate)
- `Space`: Pause/Resume simulation (in PLAY mode)
- `R`: Reset simulation (in PLAY mode)

#### EDIT Mode (Drawing Arrows)
- **Left Click on Player + Drag**: Draw arrow from player to target position
- **Right Click**: Cancel arrow drawing (while dragging) / Toggle ball possession (on player)
- `1`: Select move arrow type (green, triangle head)
- `2`: Select pass arrow type (yellow, triangle head)
- `3`: Select screen arrow type (orange, T-shaped head)
- `C`: Clear all arrows

**Note**: In EDIT mode, players are locked in position to prevent accidental movement while drawing arrows.

#### MOVE Mode (Repositioning)
- **Left Click + Drag on Player**: Move player position
- **Left Click + Drag on Arrow Start**: Move arrow (player and ball follow together)
- **Left Click + Drag on Basketball**: Move free basketball (when not held by player)
- **Right Click on Player**: Give/Take ball from player
- `C`: Clear all arrows

#### Basketball Controls
- **Right Click on Player**: Toggle ball possession
  - Give ball: Small indicator appears at player's top-right corner
  - Release ball: Ball becomes free object on court
- Ball automatically follows player when dragged in MOVE mode

#### Stage Management
- `N`: Create new stage (captures current state)
- `U`: Update current stage with current positions/arrows
- `←`: Previous stage
- `→`: Next stage
- Stages include: player positions, arrows, ball position, ball possession

#### Save/Load
- `Ctrl+S`: Save current tactics (including all stages) to JSON file
- `Ctrl+L`: Load tactics from JSON file

#### General
- `ESC`: Exit application
- `H`: Toggle help text display

## Project Structure

```
basketball_tactics/
├── core/
│   ├── player.py       # Player data model with attributes and team
│   ├── basketball.py   # Basketball object with possession tracking
│   ├── tactics.py      # Tactics and arrow data structures
│   ├── simulator.py    # Simulation engine with stats
│   ├── manager.py      # Player manager for data integration
│   └── stage.py        # Multi-stage system for sequential plays
├── ui/
│   ├── editor.py       # Main editor, game loop, and event handling
│   ├── court.py        # NBA-standard basketball court rendering
│   └── panels.py       # UI panels (strategy & stats)
├── main.py             # Entry point
└── docs/
    └── ENHANCED_FEATURES_v0.0.5.md  # Detailed feature documentation
```

## Player Attributes

Each player has the following attributes (0-100 scale):
- **3PT**: Three-point shooting ability
- **2PT**: Two-point shooting ability
- **Speed**: Movement speed
- **Defense**: Defensive capability
- **Pass**: Passing accuracy
- **Dribble**: Ball handling (affects turnover rate)

## Tactics File Format

Tactics are saved in JSON format with complete state information:

```json
{
  "name": "Pick and Roll Example",
  "players": [
    {
      "id": 1,
      "name": "Player 1",
      "position": "PG",
      "team": 0,
      "x": 400,
      "y": 500,
      "attributes": {
        "3PT": 85,
        "2PT": 75,
        "Speed": 90,
        "Defense": 70,
        "Pass": 88,
        "Dribble": 92
      }
    }
  ],
  "arrows": [
    {
      "start": [400, 500],
      "end": [450, 400],
      "player_id": 1,
      "arrow_type": "move",
      "color": [0, 255, 0]
    },
    {
      "start": [500, 400],
      "end": [500, 350],
      "player_id": 5,
      "arrow_type": "screen",
      "color": [255, 165, 0]
    }
  ],
  "basketball": {
    "x": 400,
    "y": 500,
    "visible": false,
    "held_by_player_id": 1
  },
  "stages": [
    {
      "player_positions": [...],
      "arrows": [...],
      "ball_position": [400, 500],
      "ball_possession": 1
    }
  ],
  "tags": ["Pick and Roll", "Motion Offense"],
  "description": "Classic pick and roll play with screen from center"
}
```

### Key Components

- **players**: Array of 10 players (5 offensive team=0, 5 defensive team=1)
- **arrows**: Movement/pass/screen arrows with type-specific rendering
- **basketball**: Position and possession state
- **stages**: Sequential play states for multi-stage tactics
- **tags**: Strategy classification tags
- **description**: Text description of the play

## Simulation Mechanics

- **Shooting**: Base probability modified by player's shooting attribute
  - 2PT: 45% base + modifier (e.g., 75 rating → +15% = 60% total)
  - 3PT: 35% base + modifier (e.g., 85 rating → +20% = 55% total)
  
- **Turnovers**: 15% base rate, reduced by dribble skill
  - High dribble rating decreases turnover probability
  
- **Movement**: Player speed attribute affects simulation movement rate

- **Pace**: Calculated as possessions per 48 minutes

- **Stats Tracking**: Real-time display of score, FG%, turnovers, and pace

## Workflow Best Practices

### Creating a New Play

1. **Setup (MOVE Mode)**:
   - Press `M` to enter MOVE mode
   - Drag players to starting positions
   - Right-click player to give ball possession
   - Small ball indicator appears on player

2. **Draw Tactics (EDIT Mode)**:
   - Press `E` to enter EDIT mode (players locked)
   - Press `1`/`2`/`3` to select arrow type
   - Click player, drag to draw arrow
   - Players won't move accidentally while drawing

3. **Create Stage (Optional)**:
   - Press `N` to capture current state as Stage 1
   - Return to MOVE mode, adjust positions
   - Draw new arrows in EDIT mode
   - Press `N` again for Stage 2
   - Use `←`/`→` to navigate between stages

4. **Save**:
   - Press `Ctrl+S` to save complete tactics with all stages

### Adjusting Existing Play

1. **Load**: Press `Ctrl+L` to load saved tactics
2. **Review**: Use `←`/`→` to navigate stages
3. **Modify**: 
   - MOVE mode for position adjustments
   - EDIT mode for arrow changes
4. **Update**: Press `U` to update current stage
5. **Save**: Press `Ctrl+S` to save changes

### Mode Selection Guide

- **EDIT Mode**: Use when you want to add/draw arrows without risk of moving players
- **MOVE Mode**: Use when you need to reposition players, drag arrow groups, or move basketball
- **PLAY Mode**: Use to test and simulate the play execution

## Visual Guide

### Arrow Types

- **Move Arrow (Green, ▶)**: Shows player movement path
- **Pass Arrow (Yellow, ▶)**: Indicates ball passing route
- **Screen Arrow (Orange, ┬)**: Marks screen position with T-shaped head showing screen stance

### Basketball States

- **Held by Player**: Small orange ball (6px) at player's top-right corner
- **Free Ball**: Regular orange ball (8px) on court, can be dragged
- **Toggle**: Right-click player to switch between held/free states

### Player Teams

- **Offensive Team** (Team 0): Red players (5 players)
- **Defensive Team** (Team 1): Blue players (5 players)

## Future Enhancements

- Enhanced defensive player AI with automatic positioning
- Play library with predefined NBA tactics
- Advanced statistics and heat maps
- Animation timeline editor
- Video export of simulations
- Integration with real player databases (NBA, FIBA)
- Collaborative multi-user play design
- Mobile companion app

## Requirements

- Python 3.12+
- Pygame 2.6.0+
- Virtual environment: `../rt-sandbox/bin/activate`

## Version History

### v0.0.5 (Latest)
- ✨ EDIT mode: Drawing-only workflow (players locked)
- ✨ Basketball possession system with visual indicator
- ✨ T-shaped screen arrows for visual distinction
- ✨ Right-click ball possession toggle
- 🎨 Improved mode separation for cleaner workflow

### v0.0.4
- ✨ Multi-stage system for sequential plays
- ✨ Arrow dragging with coordinated player/ball movement
- 💾 Stage-aware save/load functionality

### v0.0.3
- 🐛 Fixed defensive player color persistence after load
- ✨ Added interactive basketball object
- ✨ Ball possession tracking

### v0.0.2
- 🐛 Fixed three-point line arc-to-corner connection
- ✨ Added MOVE mode for repositioning
- ✨ Added 5 defensive players (blue team)

### v0.0.1
- 🎉 Initial release with NBA-standard court
- ✨ Basic EDIT and PLAY modes
- ✨ Three arrow types (move, pass, screen)
- ✨ Player manager integration
- 💾 JSON save/load system

## Documentation

- **README.md**: This file - quick start and overview
- **docs/ENHANCED_FEATURES_v0.0.5.md**: Detailed feature documentation with examples

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

MIT License

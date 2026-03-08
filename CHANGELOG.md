# Changelog

All notable changes to this project will be documented in this file.

## [1.2.0] - 2026-03-01
### Added
- **UI/UX Overhaul**: Completely redesigned the layout with a unified "SYSTEMS" sidebar.
- **Progress Bar**: Level-up progress visualizer added.
- **Neon Colors**: 256-color support with dynamic randomized color pools.
- **Enhanced Stability**: Added bounds-checking for all curses rendering to prevent `addwstr` ERR crashes.
- **Flicker Reduction**: Rebuilt the rendering engine using sub-windows and static/dynamic rendering splits.

## [1.1.0] - 2026-03-01
### Added
- **SRS Wall Kicks**: Improved piece rotation logic.
- **Ghost Piece**: Visualization of the landing position.
- **Hold Piece**: Strategy-enhancing piece swapping.

## [1.0.0] - 2026-03-01
### Added
- Initial core game engine and classic Tetris mechanics.
- Basic scoring and highscore persistent storage.

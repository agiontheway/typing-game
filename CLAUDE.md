# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A 2D typing game built with Pygame where players type target words displayed on screen to score points.

## Setup and Run Commands

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Run the Game
```bash
python game.py
```

## Game Architecture

### Core Components

**TypingGame Class** (`game.py:45`)
- Main game controller managing state, rendering, and game loop
- Handles user input processing and score calculations
- Manages word generation and streak tracking

**BalloonEffect Class** (`game.py:27`)
- Visual effect system for perfect word bonuses
- Renders animated expanding circles with fading alpha
- Multiple balloon effects can be active simultaneously

### Scoring System

The game implements a multi-tier scoring mechanism:

1. **Per-keystroke scoring** (`game.py:87-113`):
   - Correct keystroke: +10 points
   - Incorrect keystroke: -5 points (score cannot go below 0)

2. **Perfect word bonus** (`game.py:99-105`):
   - Triggered when completing a word with zero mistakes
   - Base bonus: 50 points
   - Multiplied by current streak: `50 * (1 + streak)`
   - Creates a balloon pop visual effect

3. **Streak multiplier** (`game.py:102`):
   - Increments on each perfect word completion
   - Resets to 0 on any mistake
   - Directly multiplies the perfect word bonus

### Visual Feedback

- Target word displayed in blue at center-top
- User input shows green characters for correct input, underscores for remaining
- Mistakes counter shows errors in current word (red)
- Active streak displayed in yellow when > 0
- Balloon effects render as expanding, fading circles on perfect completions

## Key Gameplay Logic

- Words are randomly selected from `WORD_LIST` (20 programming-related words)
- Input validation: only alphabetic characters accepted, case-insensitive
- Backspace supported for error correction (doesn't affect score)
- Game runs at 60 FPS
- ESC key exits the game

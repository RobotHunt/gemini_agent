# Gemini Agent (Python Package)

A robust local AI agent that controls the Gemini web interface via Chrome CDP.

## Features
- **Chat**: Text conversations with multi-turn memory.
- **Images**: Upload multiple images for analysis.
- **Code**: Import GitHub repositories directly for analysis.
- **Tools**: Access Deep Research, Image Generation, etc.
- **Modes**: Switch between Quick / Think / Pro.
- **Management**: List, rename, delete conversations.

## Installation

1. **Prerequisites**:
   - Google Chrome installed.
   - Python 3.9+.

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Quick Start

1. **Start Chrome in Debug Mode**:
   ```bash
   ./start_chrome.sh
   # Log in to gemini.google.com manually
   ```

2. **Run the Agent**:
   ```bash
   python3 local_agent.py
   ```

## Usage

In the agent prompt:

- **Chat**: `Why is the sky blue?`
- **Images**: `upload image1.png image2.jpg analyze these`
- **GitHub**: `import https://github.com/user/repo explain the code`
- **Tools**: `use Deep Research` or `switch to Think mode`
- **Conversations**: `list conversations`, `delete conversation "Title"`

## Package Structure
- `gemini_agent/`: Core library.
- `tests/`: Independent feature tests.
- `local_agent.py`: CLI application.

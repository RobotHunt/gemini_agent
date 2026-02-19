"""
gemini_agent — Python package for Gemini web automation via CDP.

Usage:
    from gemini_agent import GeminiBrowser, chat, modes, tools, attachments, conversations
"""

from gemini_agent.browser import GeminiBrowser
from gemini_agent import chat, modes, tools, attachments, conversations

__version__ = "0.1.0"
__all__ = ["GeminiBrowser", "chat", "modes", "tools", "attachments", "conversations"]

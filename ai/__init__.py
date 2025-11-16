"""
AI local workspace package.

This package is optional and used by the backend only when AI features are invoked.
It prefers local Ollama models; falls back to raising helpful errors if dependencies
like `ollama` or `numpy` are not installed.
"""

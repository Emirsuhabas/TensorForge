"""Backward-compatible launcher for older commands.

The maintained application code lives in src/einstein_analyzer.py.
"""

from src.einstein_analyzer import AnaPencere, HesaplamaThread, main


if __name__ == "__main__":
    main()

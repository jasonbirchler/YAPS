"""
YAPS - Yet Another Python Sequencer
A clip-based MIDI sequencer with Push 2 integration
"""

__version__ = "0.1.0"
__author__ = "Jason Birchler"

from .core import *  # Import all core classes
from .midi import *  # Import MIDI communication classes
from .engine import *  # Import sequencer engine classes
from .sequences import *  # Import sequence types

__all__ = [
    "Session", "Track", "Clip", "Device", "Port",
    "Note", "Root", "Scale", "Step", "CC", "PC",
    "MidiManager", "SequencerEngine"
]

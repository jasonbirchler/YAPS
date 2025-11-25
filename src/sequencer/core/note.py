"""
Note class for MIDI note data including pitch, velocity, and aftertouch
"""

from typing import List, Optional
from dataclasses import dataclass


@dataclass
class AftertouchMessage:
    """Represents a single aftertouch message"""
    value: int  # 0-127
    timestamp: Optional[float] = None  # Relative timing within the step


@dataclass
class Note:
    """Represents a MIDI note with pitch, velocity, and aftertouch data"""
    pitch: int  # MIDI note number (0-127)
    velocity: int  # Note velocity (0-127)
    aftertouch_messages: List[AftertouchMessage] = None
    
    def __post_init__(self):
        """Validate note parameters after initialization"""
        if not 0 <= self.pitch <= 127:
            raise ValueError(f"Note pitch must be 0-127, got {self.pitch}")
        if not 0 <= self.velocity <= 127:
            raise ValueError(f"Note velocity must be 0-127, got {self.velocity}")
        if self.aftertouch_messages is None:
            self.aftertouch_messages = []
        elif not isinstance(self.aftertouch_messages, list):
            raise TypeError("aftertouch_messages must be a list")
    
    @property
    def is_valid(self) -> bool:
        """Check if the note has valid values"""
        return (
            0 <= self.pitch <= 127 and 
            0 <= self.velocity <= 127 and
            all(0 <= at.value <= 127 for at in self.aftertouch_messages)
        )
    
    def add_aftertouch(self, value: int) -> None:
        """Add an aftertouch message to this note"""
        if not 0 <= value <= 127:
            raise ValueError("Aftertouch value must be 0-127")
        self.aftertouch_messages.append(AftertouchMessage(value))
    
    def clear_aftertouch(self) -> None:
        """Clear all aftertouch messages from this note"""
        self.aftertouch_messages.clear()
    
    def __str__(self) -> str:
        """String representation of the note"""
        return f"Note(pitch={self.pitch}, velocity={self.velocity}, aftertouch={len(self.aftertouch_messages)})"
    
    def __repr__(self) -> str:
        """Detailed string representation"""
        return (f"Note(pitch={self.pitch}, velocity={self.velocity}, "
                f"aftertouch={[at.value for at in self.aftertouch_messages]})")
    
    def copy(self) -> 'Note':
        """Create a copy of this note"""
        aftertouch_copies = [
            AftertouchMessage(at.value, at.timestamp) 
            for at in self.aftertouch_messages
        ]
        return Note(self.pitch, self.velocity, aftertouch_copies)

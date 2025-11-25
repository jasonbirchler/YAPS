"""
Root note class for representing musical roots (C, C#, D, etc.)
"""

from dataclasses import dataclass
from enum import Enum


class RootNote(Enum):
    """Enumeration of all possible root notes"""
    C = "C"
    CS = "C#"
    D = "D"
    DS = "D#"
    E = "E"
    F = "F"
    FS = "F#"
    G = "G"
    GS = "G#"
    A = "A"
    AS = "A#"
    B = "B"


@dataclass
class Root:
    """Represents a root note in music"""
    name: str
    
    def __post_init__(self):
        """Validate the root note name"""
        # Handle both flat and sharp notation
        normalized_name = self._normalize_name(self.name)
        if normalized_name not in [root.value for root in RootNote]:
            raise ValueError(f"Invalid root note: {self.name}. Must be one of: {', '.join([r.value for r in RootNote])}")
        self.name = normalized_name
    
    @classmethod
    def from_number(cls, note_number: int) -> 'Root':
        """Create a Root from a MIDI note number (0-127)"""
        if not 0 <= note_number <= 127:
            raise ValueError("Note number must be 0-127")
        
        note_names = [
            "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"
        ]
        octave = note_number // 12 - 1
        note_in_octave = note_number % 12
        root_name = note_names[note_in_octave]
        
        return cls(root_name)
    
    @property
    def midi_number(self) -> int:
        """Get the MIDI note number for the root note (default to octave 4, MIDI 60 = C4)"""
        note_numbers = {
            "C": 60, "C#": 61, "D": 62, "D#": 63, "E": 64, "F": 65,
            "F#": 66, "G": 67, "G#": 68, "A": 69, "A#": 70, "B": 71
        }
        return note_numbers.get(self.name, 60)
    
    def _normalize_name(self, name: str) -> str:
        """Normalize root note name (handle flats by converting to sharps)"""
        name = name.upper().strip()
        
        # Handle flat notation
        flat_to_sharp = {
            "DB": "C#", "EB": "D#", "FB": "E", "GB": "F#", 
            "AB": "G#", "BB": "A#", "CB": "B"
        }
        
        if name in flat_to_sharp:
            return flat_to_sharp[name]
        
        return name
    
    def __str__(self) -> str:
        """String representation"""
        return self.name
    
    def __repr__(self) -> str:
        """Detailed string representation"""
        return f"Root('{self.name}')"
    
    def copy(self) -> 'Root':
        """Create a copy of this root"""
        return Root(self.name)

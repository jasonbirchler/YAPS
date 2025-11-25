"""
CC (Control Change) class for MIDI control change messages
"""

from dataclasses import dataclass
from typing import Dict, Optional
from enum import Enum


class CommonCCNumbers(Enum):
    """Common MIDI Control Change numbers for reference"""
    VOLUME = 7
    PAN = 10
    EXPRESSION = 11
    SUSTAIN = 64
    MODULATION = 1
    PORTAMENTO = 5
    BALANCE = 8
    RESONANCE = 71
    CUTOFF_FREQ = 74
    ATTACK = 73
    DECAY = 75
    RELEASE = 72
    VIBRATO = 77
    CHORUS = 93
    REVERB = 91
    DELAY = 94
    ALL_NOTES_OFF = 123


@dataclass
class CC:
    """Represents a MIDI Control Change message"""
    name: str
    value: int  # 0-127
    
    # Optional additional properties
    description: str = ""
    min_value: int = 0
    max_value: int = 127
    
    def __post_init__(self):
        """Validate CC parameters after initialization"""
        if not 0 <= self.value <= 127:
            raise ValueError(f"CC value must be 0-127, got {self.value}")
        if self.min_value > self.max_value:
            raise ValueError(f"min_value ({self.min_value}) cannot be greater than max_value ({self.max_value})")
        if not self.min_value <= self.value <= self.max_value:
            raise ValueError(f"CC value {self.value} must be within range [{self.min_value}, {self.max_value}]")
    
    @classmethod
    def from_number(cls, cc_number: int, value: int, description: str = "") -> 'CC':
        """Create a CC from a MIDI CC number with common name mapping"""
        cc_names = {
            1: "Modulation",
            5: "Portamento Time", 
            7: "Volume",
            8: "Balance",
            10: "Pan",
            11: "Expression",
            64: "Sustain",
            71: "Resonance",
            72: "Release Time",
            73: "Attack Time",
            74: "Cutoff Frequency",
            77: "Vibrato",
            91: "Reverb",
            93: "Chorus",
            94: "Delay",
            123: "All Notes Off",
        }
        
        name = cc_names.get(cc_number, f"CC{cc_number:03d}")
        return cls(name, value, description)
    
    @property
    def cc_number(self) -> Optional[int]:
        """Get the MIDI CC number if this is a standard CC"""
        standard_numbers = {
            "Modulation": 1,
            "Portamento Time": 5,
            "Volume": 7,
            "Balance": 8,
            "Pan": 10,
            "Expression": 11,
            "Sustain": 64,
            "Resonance": 71,
            "Release Time": 72,
            "Attack Time": 73,
            "Cutoff Frequency": 74,
            "Vibrato": 77,
            "Reverb": 91,
            "Chorus": 93,
            "Delay": 94,
            "All Notes Off": 123,
        }
        
        # Try exact match first
        if self.name in standard_numbers:
            return standard_numbers[self.name]
        
        # Try to extract number from CCnnn format
        if self.name.startswith("CC") and len(self.name) == 5:
            try:
                return int(self.name[2:])
            except ValueError:
                pass
        
        return None
    
    @property
    def normalized_value(self) -> float:
        """Get the CC value normalized to 0.0-1.0 range"""
        range_size = self.max_value - self.min_value
        if range_size == 0:
            return 0.0
        return (self.value - self.min_value) / range_size
    
    def set_normalized_value(self, normalized_value: float) -> None:
        """Set the CC value from a normalized 0.0-1.0 range"""
        if not 0.0 <= normalized_value <= 1.0:
            raise ValueError("Normalized value must be 0.0-1.0")
        
        range_size = self.max_value - self.min_value
        self.value = int(self.min_value + (normalized_value * range_size))
    
    def copy(self) -> 'CC':
        """Create a copy of this CC"""
        return CC(self.name, self.value, self.description, self.min_value, self.max_value)
    
    def __str__(self) -> str:
        """String representation"""
        return f"{self.name}={self.value}"
    
    def __repr__(self) -> str:
        """Detailed string representation"""
        return (f"CC(name='{self.name}', value={self.value}, "
                f"description='{self.description}', range=[{self.min_value}, {self.max_value}])")

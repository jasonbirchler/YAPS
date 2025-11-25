"""
PC (Program Change) class for MIDI program change messages
"""

from dataclasses import dataclass
from typing import Dict, List
from enum import Enum


class GeneralMIDIPrograms(Enum):
    """General MIDI program numbers (0-127) for common instruments"""
    # Piano (1-8)
    ACOUSTIC_GRAND_PIANO = 1
    BRIGHT_ACOUSTIC_PIANO = 2
    ELECTRIC_GRAND_PIANO = 3
    HONKY_TONK_PIANO = 4
    ELECTRIC_PIANO_1 = 5
    ELECTRIC_PIANO_2 = 6
    HARPSICHORD = 7
    CLAVINET = 8
    
    # Chromatic Percussion (9-16)
    CELESTA = 9
    GLOCKENSPIEL = 10
    MUSIC_BOX = 11
    VIBRAPHONE = 12
    MARIMBA = 13
    XYLOPHONE = 14
    TUBULAR_BELLS = 15
    DULCIMER = 16
    
    # Organ (17-24)
    DRAWBAR_ORGAN = 17
    PERCUSSIVE_ORGAN = 18
    ROCK_ORGAN = 19
    CHURCH_ORGAN = 20
    REED_ORGAN = 21
    ACCORDION = 22
    HARMONICA = 23
    TANGO_ACCORDION = 24
    
    # Guitar (25-32)
    ACOUSTIC_NYLON_GUITAR = 25
    ACOUSTIC_STEEL_GUITAR = 26
    ELECTRIC_JAZZ_GUITAR = 27
    ELECTRIC_CLEAN_GUITAR = 28
    ELECTRIC_MUTED_GUITAR = 29
    OVERDRIVEN_GUITAR = 30
    DISTORTION_GUITAR = 31
    GUITAR_HARMONICS = 32
    
    # Bass (33-40)
    ACOUSTIC_BASS = 33
    ELECTRIC_FINGER_BASS = 34
    ELECTRIC_PICK_BASS = 35
    FRETLESS_BASS = 36
    SLAP_BASS_1 = 37
    SLAP_BASS_2 = 38
    SYNTH_BASS_1 = 39
    SYNTH_BASS_2 = 40


@dataclass
class PC:
    """Represents a MIDI Program Change message"""
    name: str
    value: int  # 0-127
    description: str = ""
    
    def __post_init__(self):
        """Validate PC parameters after initialization"""
        if not 0 <= self.value <= 127:
            raise ValueError(f"PC value must be 0-127, got {self.value}")
    
    @classmethod
    def from_gm_program(cls, gm_program: GeneralMIDIPrograms) -> 'PC':
        """Create a PC from a General MIDI program"""
        name = gm_program.name.replace('_', ' ').title()
        description = f"General MIDI {gm_program.name.replace('_', ' ')}"
        return cls(name, gm_program.value, description)
    
    @classmethod
    def from_number(cls, program_number: int, name: str = "", description: str = "") -> 'PC':
        """Create a PC from a MIDI program number"""
        if name == "":
            name = f"Program {program_number + 1}"  # MIDI programs are 1-128
        if description == "":
            description = f"MIDI Program {program_number + 1}"
        return cls(name, program_number, description)
    
    @property
    def gm_category(self) -> str:
        """Get the General MIDI category for this program"""
        if self.value <= 7:
            return "Piano"
        elif self.value <= 15:
            return "Chromatic Percussion"
        elif self.value <= 23:
            return "Organ"
        elif self.value <= 31:
            return "Guitar"
        elif self.value <= 39:
            return "Bass"
        elif self.value <= 47:
            return "Strings"
        elif self.value <= 55:
            return "Ensemble"
        elif self.value <= 63:
            return "Brass"
        elif self.value <= 71:
            return "Reed"
        elif self.value <= 79:
            return "Pipe"
        elif self.value <= 87:
            return "Synth Lead"
        elif self.value <= 95:
            return "Synth Pad"
        elif self.value <= 103:
            return "Synth Effects"
        elif self.value <= 111:
            return "Ethnic"
        elif self.value <= 119:
            return "Percussive"
        elif self.value <= 127:
            return "Sound Effects"
        else:
            return "Unknown"
    
    def copy(self) -> 'PC':
        """Create a copy of this PC"""
        return PC(self.name, self.value, self.description)
    
    def __str__(self) -> str:
        """String representation"""
        return f"{self.name} ({self.value + 1})"
    
    def __repr__(self) -> str:
        """Detailed string representation"""
        return (f"PC(name='{self.name}', value={self.value}, "
                f"description='{self.description}', category='{self.gm_category}')")
    
    @classmethod
    def get_common_programs(cls) -> List['PC']:
        """Get a list of commonly used PC programs"""
        return [
            cls.from_gm_program(GeneralMIDIPrograms.ACOUSTIC_GRAND_PIANO),
            cls.from_gm_program(GeneralMIDIPrograms.ELECTRIC_PIANO_1),
            cls.from_gm_program(GeneralMIDIPrograms.OVERDRIVEN_GUITAR),
            cls.from_gm_program(GeneralMIDIPrograms.ACOUSTIC_BASS),
            cls.from_gm_program(GeneralMIDIPrograms.SLAP_BASS_1),
            cls.from_gm_program(GeneralMIDIPrograms.HARPSICHORD),
            cls.from_gm_program(GeneralMIDIPrograms.CHURCH_ORGAN),
            cls.from_gm_program(GeneralMIDIPrograms.VIBRAPHONE),
            cls.from_gm_program(GeneralMIDIPrograms.SYNTH_BASS_1),
        ]

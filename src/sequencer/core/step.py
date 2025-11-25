"""
Step class for representing individual steps in a sequence
"""

from typing import List, Optional, Union
from dataclasses import dataclass, field
from .note import Note
from .cc import CC
from .pc import PC


@dataclass
class Step:
    """Represents a single step in a sequence"""
    notes: List[Note] = field(default_factory=list)
    length: float = 1.0  # Musical division (1.0 = quarter note, 0.5 = eighth note, etc.)
    cc_messages: List[CC] = field(default_factory=list)
    pc_messages: List[PC] = field(default_factory=list)
    
    # Optional timing and velocity information
    velocity_multiplier: float = 1.0  # Multiplies note velocities
    gate_length: float = 0.8  # Note on time as fraction of step length
    probability: float = 1.0  # Probability this step will trigger (0.0-1.0)
    
    # Display and UI properties
    is_enabled: bool = True
    accent: bool = False  # Accent this step
    slide: bool = False  # Legato/slide to next step
    
    def __post_init__(self):
        """Validate step parameters after initialization"""
        if not 0 < self.length <= 4.0:
            raise ValueError(f"Step length must be > 0 and <= 4.0, got {self.length}")
        if not 0.0 <= self.velocity_multiplier <= 2.0:
            raise ValueError(f"Velocity multiplier must be 0.0-2.0, got {self.velocity_multiplier}")
        if not 0.0 <= self.gate_length <= 1.0:
            raise ValueError(f"Gate length must be 0.0-1.0, got {self.gate_length}")
        if not 0.0 <= self.probability <= 1.0:
            raise ValueError(f"Probability must be 0.0-1.0, got {self.probability}")
    
    def add_note(self, note: Note) -> None:
        """Add a note to this step"""
        if not isinstance(note, Note):
            raise TypeError("note must be a Note instance")
        self.notes.append(note)
    
    def add_notes(self, notes: List[Note]) -> None:
        """Add multiple notes to this step"""
        for note in notes:
            self.add_note(note)
    
    def remove_note_at(self, index: int) -> None:
        """Remove a note at the specified index"""
        if 0 <= index < len(self.notes):
            self.notes.pop(index)
        else:
            raise IndexError(f"Note index {index} out of range")
    
    def clear_notes(self) -> None:
        """Remove all notes from this step"""
        self.notes.clear()
    
    def add_cc(self, cc: CC) -> None:
        """Add a CC message to this step"""
        if not isinstance(cc, CC):
            raise TypeError("cc must be a CC instance")
        self.cc_messages.append(cc)
    
    def remove_cc_at(self, index: int) -> None:
        """Remove a CC message at the specified index"""
        if 0 <= index < len(self.cc_messages):
            self.cc_messages.pop(index)
        else:
            raise IndexError(f"CC index {index} out of range")
    
    def clear_cc(self) -> None:
        """Remove all CC messages from this step"""
        self.cc_messages.clear()
    
    def add_pc(self, pc: PC) -> None:
        """Add a PC message to this step"""
        if not isinstance(pc, PC):
            raise TypeError("pc must be a PC instance")
        self.pc_messages.append(pc)
    
    def remove_pc_at(self, index: int) -> None:
        """Remove a PC message at the specified index"""
        if 0 <= index < len(self.pc_messages):
            self.pc_messages.pop(index)
        else:
            raise IndexError(f"PC index {index} out of range")
    
    def clear_pc(self) -> None:
        """Remove all PC messages from this step"""
        self.pc_messages.clear()
    
    @property
    def has_notes(self) -> bool:
        """Check if this step has any notes"""
        return len(self.notes) > 0
    
    @property
    def has_cc(self) -> bool:
        """Check if this step has any CC messages"""
        return len(self.cc_messages) > 0
    
    @property
    def has_pc(self) -> bool:
        """Check if this step has any PC messages"""
        return len(self.pc_messages) > 0
    
    @property
    def has_data(self) -> bool:
        """Check if this step has any musical data"""
        return self.has_notes or self.has_cc or self.has_pc
    
    def get_total_notes(self) -> int:
        """Get total number of notes in this step"""
        return len(self.notes)
    
    def copy(self) -> 'Step':
        """Create a copy of this step"""
        notes_copy = [note.copy() for note in self.notes]
        cc_copy = [cc.copy() for cc in self.cc_messages]
        pc_copy = [pc.copy() for pc in self.pc_messages]
        
        return Step(
            notes=notes_copy,
            length=self.length,
            cc_messages=cc_copy,
            pc_messages=pc_copy,
            velocity_multiplier=self.velocity_multiplier,
            gate_length=self.gate_length,
            probability=self.probability,
            is_enabled=self.is_enabled,
            accent=self.accent,
            slide=self.slide
        )
    
    def __str__(self) -> str:
        """String representation"""
        note_count = len(self.notes)
        cc_count = len(self.cc_messages)
        pc_count = len(self.pc_messages)
        status = "enabled" if self.is_enabled else "disabled"
        
        return (f"Step({note_count} notes, {cc_count} CC, {pc_count} PC, "
                f"length={self.length}, {status})")
    
    def __repr__(self) -> str:
        """Detailed string representation"""
        return (f"Step(notes={len(self.notes)}, length={self.length}, "
                f"cc_messages={len(self.cc_messages)}, pc_messages={len(self.pc_messages)})")

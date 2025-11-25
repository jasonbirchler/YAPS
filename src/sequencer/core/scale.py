"""
Scale class for representing musical scales (major, minor, pentatonic, etc.)
"""

from typing import List, Dict, Tuple
from dataclasses import dataclass
from .root import Root


class ScaleType:
    """Container for different scale definitions"""
    
    # Scale definitions as semitone intervals from the root
    SCALES: Dict[str, List[int]] = {
        # 7-note scales (diatonic scales)
        "major": [0, 2, 4, 5, 7, 9, 11],          # Ionian
        "natural_minor": [0, 2, 3, 5, 7, 8, 10],  # Aeolian
        "dorian": [0, 2, 3, 5, 7, 9, 10],         # Dorian mode
        "phrygian": [0, 1, 3, 5, 7, 8, 10],       # Phrygian mode
        "lydian": [0, 2, 4, 6, 7, 9, 11],         # Lydian mode
        "mixolydian": [0, 2, 4, 5, 7, 9, 10],     # Mixolydian mode
        "locrian": [0, 1, 3, 5, 6, 8, 10],        # Locrian mode
        "harmonic_minor": [0, 2, 3, 5, 7, 8, 11], # Harmonic minor
        "melodic_minor": [0, 2, 3, 5, 7, 9, 11],  # Melodic minor (ascending)
        
        # 5-note scales (pentatonic scales)
        "major_pentatonic": [0, 2, 4, 7, 9],
        "minor_pentatonic": [0, 3, 5, 7, 10],
        "blues": [0, 3, 5, 6, 7, 10],  # Blues scale (6 notes)
        
        # Other common scales
        "chromatic": list(range(12)),              # All 12 semitones
        "whole_tone": [0, 2, 4, 6, 8, 10],        # Whole tone scale
        "diminished": [0, 1, 3, 4, 6, 7, 9, 10],  # Diminished (8 notes)
    }


@dataclass
class Scale:
    """Represents a musical scale with root and scale type"""
    name: str
    root: Root
    notes: List[int] = None  # MIDI note numbers in the scale
    
    def __post_init__(self):
        """Validate scale name and generate notes"""
        if self.name not in ScaleType.SCALES:
            available_scales = ", ".join(ScaleType.SCALES.keys())
            raise ValueError(f"Unknown scale: {self.name}. Available scales: {available_scales}")
        
        self.notes = self._generate_notes()
    
    def _generate_notes(self) -> List[int]:
        """Generate MIDI note numbers for the scale"""
        scale_intervals = ScaleType.SCALES[self.name]
        root_midi = self.root.midi_number
        
        # Generate notes in octaves 3-6 for flexibility
        notes = []
        for octave in range(2, 7):  # Octaves 2-6
            octave_base = root_midi + (octave - 4) * 12  # Root MIDI is in octave 4
            for interval in scale_intervals:
                note = octave_base + interval
                if 0 <= note <= 127:  # Valid MIDI range
                    notes.append(note)
        
        return sorted(set(notes))  # Remove duplicates and sort
    
    @property
    def intervals(self) -> List[int]:
        """Get the semitone intervals for this scale"""
        return ScaleType.SCALES[self.name]
    
    def is_note_in_scale(self, note: int) -> bool:
        """Check if a MIDI note is in this scale"""
        return note in self.notes
    
    def get_scale_degree(self, note: int) -> int:
        """Get the scale degree (1-7 for diatonic scales, etc.) for a note"""
        if not self.is_note_in_scale(note):
            return -1
        
        # Find which octave and position in the scale
        root_midi = self.root.midi_number
        intervals = self.intervals
        
        # Adjust note to same octave as root
        note_in_root_octave = root_midi + ((note - root_midi) % 12)
        
        # Find the interval that matches
        for i, interval in enumerate(intervals):
            if root_midi + interval == note_in_root_octave:
                return i + 1
        
        return -1
    
    @classmethod
    def get_available_scales(cls) -> List[str]:
        """Get list of all available scale names"""
        return list(ScaleType.SCALES.keys())
    
    def copy(self) -> 'Scale':
        """Create a copy of this scale"""
        return Scale(self.name, self.root.copy())
    
    def __str__(self) -> str:
        """String representation"""
        return f"{self.root.name} {self.name}"
    
    def __repr__(self) -> str:
        """Detailed string representation"""
        return f"Scale(name='{self.name}', root={self.root!r})"

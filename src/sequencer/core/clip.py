"""
Clip class for representing clips in tracks
"""

from enum import Enum
from dataclasses import dataclass, field
from .sequence import Sequence

class ClipType(Enum):
    """Types of clips in the sequencer"""
    ONESHOT = "oneshot"
    LOOP = "loop"
    GATE = "gate"


@dataclass
class Clip:
    """Represents a clip that contains a sequence"""
    name: str = "Untitled Clip"
    clip_type: ClipType = ClipType.LOOP
    sequence: Sequence = field(default_factory=lambda: Sequence())
    is_armed: bool = False  # Whether the clip is ready to be triggered
    is_playing: bool = False
    is_selected: bool = False  # Whether this clip is currently selected
    color: str = "white"  # For UI display
    
    # Timing and playback properties
    loop_length: int = 1  # Number of bars to loop (for LOOP type)
    gate_time: float = 1.0  # Length of note on for GATE type (in bars)
    quantization: str = "bar"  # "bar", "beat", "step"
    
    # Playback state
    current_bar: int = 0
    total_bars: int = 0
    
    def __post_init__(self):
        """Initialize clip properties"""
        self.update_total_bars()
    
    @property
    def has_data(self) -> bool:
        """Check if the clip has any musical data"""
        return self.sequence.has_data
    
    @property
    def is_empty(self) -> bool:
        """Check if the clip is empty (no data)"""
        return not self.has_data
    
    def arm(self) -> None:
        """Arm the clip for triggering"""
        self.is_armed = True
    
    def disarm(self) -> None:
        """Disarm the clip"""
        self.is_armed = False
    
    def trigger(self) -> None:
        """Trigger the clip to start playing"""
        if not self.is_empty and self.is_armed:
            self.is_playing = True
            self.current_bar = 0
            self.sequence.reset()
    
    def stop(self) -> None:
        """Stop the clip from playing"""
        self.is_playing = False
        self.current_bar = 0
    
    def stop_at_bar_boundary(self) -> None:
        """Schedule the clip to stop at the next bar boundary"""
        # This would be handled by the sequencer engine
        # For now, just mark that we want to stop
        pass
    
    def set_sequence(self, sequence: Sequence) -> None:
        """Set the sequence for this clip"""
        self.sequence = sequence
        self.update_total_bars()
    
    def duplicate(self) -> 'Clip':
        """Create a duplicate of this clip"""
        return Clip(
            name=f"{self.name} Copy",
            clip_type=self.clip_type,
            sequence=self.sequence.duplicate(),
            is_armed=False,
            is_playing=False,
            is_selected=False,
            color=self.color,
            loop_length=self.loop_length,
            gate_time=self.gate_time,
            quantization=self.quantization
        )
    
    def clear(self) -> None:
        """Clear all data from the clip"""
        self.sequence.clear_all_data()
        self.stop()
    
    def update_total_bars(self) -> None:
        """Calculate and update the total bars for this clip"""
        if self.clip_type == ClipType.LOOP:
            self.total_bars = self.loop_length
        else:
            # For ONESHOT and GATE, calculate based on sequence length
            # Assuming 4 beats per bar and sequence step = quarter note
            steps_per_bar = 4
            total_steps = self.sequence.get_step_count()
            self.total_bars = max(1, (total_steps + steps_per_bar - 1) // steps_per_bar)
    
    def set_loop_length(self, bars: int) -> None:
        """Set the loop length in bars"""
        if not 1 <= bars <= 64:
            raise ValueError("Loop length must be between 1 and 64 bars")
        
        if self.clip_type != ClipType.LOOP:
            raise ValueError("Loop length can only be set for LOOP clips")
        
        self.loop_length = bars
        self.update_total_bars()
    
    def set_gate_time(self, bars: float) -> None:
        """Set the gate time in bars"""
        if not 0.1 <= bars <= 16.0:
            raise ValueError("Gate time must be between 0.1 and 16.0 bars")
        
        if self.clip_type != ClipType.GATE:
            raise ValueError("Gate time can only be set for GATE clips")
        
        self.gate_time = bars
    
    def get_playback_info(self) -> dict:
        """Get information about current playback state"""
        return {
            "name": self.name,
            "type": self.clip_type.value,
            "is_playing": self.is_playing,
            "is_armed": self.is_armed,
            "is_selected": self.is_selected,
            "current_bar": self.current_bar,
            "total_bars": self.total_bars,
            "has_data": self.has_data,
            "sequence_steps": self.sequence.get_step_count()
        }
    
    def advance_playback(self) -> None:
        """Advance the clip playback (called by sequencer engine)"""
        if not self.is_playing:
            return
        
        if self.clip_type == ClipType.ONESHOT:
            # ONESHOT plays once and stops
            self.current_bar += 1
            if self.current_bar >= self.total_bars:
                self.stop()
        
        elif self.clip_type == ClipType.LOOP:
            # LOOP continues indefinitely
            self.current_bar = (self.current_bar + 1) % self.loop_length
        
        elif self.clip_type == ClipType.GATE:
            # GATE plays for specified duration then stops
            self.current_bar += 1
            if self.current_bar >= self.gate_time:
                self.stop()
    
    @classmethod
    def create_empty(cls, name: str = "Empty", clip_type: ClipType = ClipType.LOOP) -> 'Clip':
        """Create an empty clip"""
        return Clip(name=name, clip_type=clip_type, sequence=Sequence(name="Empty"))
    
    @classmethod
    def create_drum_clip(cls, name: str = "Drums") -> 'Clip':
        """Create a clip with a drum sequence"""
        sequence = Sequence(name=f"{name} Sequence")
        sequence.set_sequence_type("drum")
        
        return Clip(
            name=name,
            clip_type=ClipType.LOOP,
            sequence=sequence,
            color="red",
            loop_length=1
        )

    def __str__(self) -> str:
        """String representation"""
        status = []
        if self.is_playing:
            status.append("playing")
        elif self.is_armed:
            status.append("armed")
        if self.is_selected:
            status.append("selected")
        
        status_str = f" ({', '.join(status)})" if status else ""
        return f"Clip('{self.name}', type={self.clip_type.value}){status_str}"
    
    def __repr__(self) -> str:
        """Detailed string representation"""
        return (f"Clip(name='{self.name}', type={self.clip_type!r}, "
                f"sequence={self.sequence!r}, is_playing={self.is_playing})")

"""
Base sequence type class for different sequence algorithms
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any
from dataclasses import dataclass
from ..core.step import Step


@dataclass
class SequenceType(ABC):
    """Abstract base class for all sequence types"""
    name: str
    description: str = ""
    
    @abstractmethod
    def generate_steps(self, step_count: int, **kwargs) -> List[Step]:
        """Generate a list of steps according to this sequence type"""
        pass
    
    @abstractmethod
    def get_parameters(self) -> Dict[str, Any]:
        """Get the parameters that can be configured for this sequence type"""
        pass
    
    @abstractmethod
    def set_parameters(self, **kwargs) -> None:
        """Set parameters for this sequence type"""
        pass
    
    @property
    def supports_probability(self) -> bool:
        """Whether this sequence type supports probability settings"""
        return False
    
    @property
    def supports_accent(self) -> bool:
        """Whether this sequence type supports accent settings"""
        return True
    
    @property
    def supports_gate_length(self) -> bool:
        """Whether this sequence type supports gate length settings"""
        return True
    
    def validate_step_count(self, step_count: int) -> int:
        """Validate and return a valid step count"""
        if not 1 <= step_count <= 64:
            raise ValueError(f"Step count must be between 1 and 64, got {step_count}")
        return step_count


class StandardSequenceType(SequenceType):
    """Standard step sequencer - simple linear stepping"""
    
    def __init__(self, step_count: int = 16, gate_length: float = 0.8):
        super().__init__("standard", "Basic step sequencer with linear progression")
        self.step_count = step_count
        self.gate_length = gate_length
        self.velocity = 100
    
    def generate_steps(self, step_count: int = None, **kwargs) -> List[Step]:
        """Generate standard step sequence"""
        if step_count is None:
            step_count = self.step_count
        step_count = self.validate_step_count(step_count)
        
        steps = []
        for i in range(step_count):
            step = Step(
                length=1.0,
                gate_length=kwargs.get('gate_length', self.gate_length),
                is_enabled=True,
                velocity_multiplier=1.0
            )
            
            # Add a note if specified
            if 'note' in kwargs:
                from ..core.note import Note
                note = kwargs['note']
                if isinstance(note, int):
                    note = Note(note, kwargs.get('velocity', self.velocity))
                step.add_note(note)
            
            steps.append(step)
        
        return steps
    
    def get_parameters(self) -> Dict[str, Any]:
        """Get parameters for standard sequence"""
        return {
            "step_count": self.step_count,
            "gate_length": self.gate_length,
            "velocity": self.velocity
        }
    
    def set_parameters(self, **kwargs) -> None:
        """Set parameters for standard sequence"""
        if 'step_count' in kwargs:
            self.step_count = self.validate_step_count(kwargs['step_count'])
        if 'gate_length' in kwargs:
            self.gate_length = max(0.1, min(1.0, kwargs['gate_length']))
        if 'velocity' in kwargs:
            self.velocity = max(1, min(127, kwargs['velocity']))


class EuclideanSequenceType(SequenceType):
    """Euclidean rhythm generator - distributes hits as evenly as possible"""
    
    def __init__(self, hits: int = 4, steps: int = 16):
        super().__init__("euclidean", "Euclidean rhythm generator - distributes hits evenly")
        self.hits = hits  # Number of hits/triggers
        self.steps = steps  # Total steps in the pattern
        self.velocity = 100
    
    def generate_steps(self, step_count: int = None, **kwargs) -> List[Step]:
        """Generate Euclidean rhythm sequence"""
        if step_count is None:
            step_count = self.steps
        step_count = self.validate_step_count(step_count)
        
        # Get parameters
        hits = kwargs.get('hits', self.hits)
        if not 0 <= hits <= step_count:
            raise ValueError(f"Hits must be between 0 and {step_count}, got {hits}")
        
        # Euclidean algorithm to distribute hits evenly
        pattern = self._euclidean_pattern(hits, step_count)
        
        steps = []
        for i, should_trigger in enumerate(pattern):
            step = Step(
                length=1.0,
                gate_length=kwargs.get('gate_length', 0.8),
                is_enabled=should_trigger,
                velocity_multiplier=1.0 if should_trigger else 0.0
            )
            
            # Add a note if this step should trigger
            if should_trigger and 'note' in kwargs:
                from ..core.note import Note
                note = kwargs['note']
                if isinstance(note, int):
                    note = Note(note, kwargs.get('velocity', self.velocity))
                step.add_note(note)
            
            steps.append(step)
        
        return steps
    
    def _euclidean_pattern(self, hits: int, steps: int) -> List[bool]:
        """Generate a Euclidean pattern using the Bjorklund algorithm"""
        if hits == 0:
            return [False] * steps
        if hits == steps:
            return [True] * steps
        
        pattern = []
        bucket = 0
        
        for i in range(steps):
            bucket += hits
            if bucket >= steps:
                bucket -= steps
                pattern.append(True)
            else:
                pattern.append(False)
        
        return pattern
    
    def get_parameters(self) -> Dict[str, Any]:
        """Get parameters for Euclidean sequence"""
        return {
            "hits": self.hits,
            "steps": self.steps,
            "velocity": self.velocity
        }
    
    def set_parameters(self, **kwargs) -> None:
        """Set parameters for Euclidean sequence"""
        if 'hits' in kwargs:
            hits = kwargs['hits']
            max_hits = kwargs.get('steps', self.steps)
            if not 0 <= hits <= max_hits:
                raise ValueError(f"Hits must be between 0 and {max_hits}, got {hits}")
            self.hits = hits
        
        if 'steps' in kwargs:
            self.steps = self.validate_step_count(kwargs['steps'])
        
        if 'velocity' in kwargs:
            self.velocity = max(1, min(127, kwargs['velocity']))


class VectorSequenceType(SequenceType):
    """Vector sequencing - morphs between different patterns"""
    
    def __init__(self, patterns: List[List[bool]] = None):
        super().__init__("vector", "Vector sequencing - morphs between patterns")
        self.patterns = patterns or [
            [True, False, True, False, True, False, True, False],  # Pattern A
            [True, True, False, False, True, True, False, False],  # Pattern B
            [False, True, True, True, False, True, True, True],    # Pattern C
            [True, False, False, True, False, False, True, False], # Pattern D
        ]
        self.current_position = 0.0  # Position in vector space (0.0 to 1.0)
        self.velocity = 100
    
    def generate_steps(self, step_count: int = None, **kwargs) -> List[Step]:
        """Generate vector sequencing pattern"""
        if step_count is None:
            step_count = 16
        step_count = self.validate_step_count(step_count)
        
        # Get morphing position
        position = kwargs.get('position', self.current_position)
        position = max(0.0, min(1.0, position))
        
        # Morph between nearest patterns
        if len(self.patterns) == 0:
            return [Step(is_enabled=False) for _ in range(step_count)]
        
        if len(self.patterns) == 1:
            pattern = self.patterns[0][:step_count]
            if len(pattern) < step_count:
                pattern.extend([False] * (step_count - len(pattern)))
        else:
            # Interpolate between two patterns
            pattern_idx = position * (len(self.patterns) - 1)
            idx1 = int(pattern_idx)
            idx2 = min(idx1 + 1, len(self.patterns) - 1)
            frac = pattern_idx - idx1
            
            pattern1 = self.patterns[idx1][:step_count]
            pattern2 = self.patterns[idx2][:step_count]
            
            # Extend patterns if needed
            while len(pattern1) < step_count:
                pattern1.append(False)
            while len(pattern2) < step_count:
                pattern2.append(False)
            
            # Interpolate
            pattern = []
            for i in range(step_count):
                val1 = 1.0 if pattern1[i] else 0.0
                val2 = 1.0 if pattern2[i] else 0.0
                interpolated = val1 + frac * (val2 - val1)
                pattern.append(interpolated > 0.5)  # Threshold
        
        steps = []
        for i, should_trigger in enumerate(pattern):
            step = Step(
                length=1.0,
                gate_length=kwargs.get('gate_length', 0.8),
                is_enabled=should_trigger,
                velocity_multiplier=1.0 if should_trigger else 0.0
            )
            
            if should_trigger and 'note' in kwargs:
                from ..core.note import Note
                note = kwargs['note']
                if isinstance(note, int):
                    note = Note(note, kwargs.get('velocity', self.velocity))
                step.add_note(note)
            
            steps.append(step)
        
        return steps
    
    def get_parameters(self) -> Dict[str, Any]:
        """Get parameters for vector sequence"""
        return {
            "patterns": len(self.patterns),
            "current_position": self.current_position,
            "velocity": self.velocity
        }
    
    def set_parameters(self, **kwargs) -> None:
        """Set parameters for vector sequence"""
        if 'patterns' in kwargs:
            patterns = kwargs['patterns']
            if isinstance(patterns, list) and all(isinstance(p, list) for p in patterns):
                self.patterns = patterns
        
        if 'current_position' in kwargs:
            pos = kwargs['current_position']
            self.current_position = max(0.0, min(1.0, pos))
        
        if 'velocity' in kwargs:
            self.velocity = max(1, min(127, kwargs['velocity']))


class DrumSequenceType(SequenceType):
    """Drum-specific sequence type with kick, snare, hat patterns"""
    
    def __init__(self, kick_pattern: List[bool] = None, 
                 snare_pattern: List[bool] = None, 
                 hat_pattern: List[bool] = None):
        super().__init__("drum", "Drum-specific sequencing with kick, snare, hat")
        
        # Default drum patterns
        self.kick_pattern = kick_pattern or [True, False, False, False, False, False, False, False] * 2
        self.snare_pattern = snare_pattern or [False, False, False, False, True, False, False, False] * 2
        self.hat_pattern = hat_pattern or [True] * 16  # Closed hi-hat on every step
    
    def generate_steps(self, step_count: int = None, **kwargs) -> List[Step]:
        """Generate drum sequence with kick, snare, and hat patterns"""
        if step_count is None:
            step_count = max(len(self.kick_pattern), len(self.snare_pattern), len(self.hat_pattern))
        step_count = self.validate_step_count(step_count)
        
        # Ensure patterns are the right length
        kick_pattern = self._extend_pattern(self.kick_pattern, step_count)
        snare_pattern = self._extend_pattern(self.snare_pattern, step_count)
        hat_pattern = self._extend_pattern(self.hat_pattern, step_count)
        
        steps = []
        for i in range(step_count):
            step = Step(length=1.0, gate_length=kwargs.get('gate_length', 0.3))
            
            # Add drum notes based on patterns
            from ..core.note import Note
            
            if kick_pattern[i]:
                # Kick drum - low frequency (note 36 in GM)
                kick_note = Note(36, kwargs.get('kick_velocity', 120))
                step.add_note(kick_note)
            
            if snare_pattern[i]:
                # Snare drum - medium frequency (note 38 in GM)
                snare_note = Note(38, kwargs.get('snare_velocity', 100))
                step.add_note(snare_note)
            
            if hat_pattern[i]:
                # Hi-hat - high frequency (note 42 in GM)
                hat_note = Note(42, kwargs.get('hat_velocity', 80))
                step.add_note(hat_note)
            
            step.is_enabled = step.has_notes
            steps.append(step)
        
        return steps
    
    def _extend_pattern(self, pattern: List[bool], target_length: int) -> List[bool]:
        """Extend or truncate pattern to target length"""
        if len(pattern) == target_length:
            return pattern[:]
        elif len(pattern) < target_length:
            # Repeat pattern to fill target length
            extended = []
            for i in range(target_length):
                extended.append(pattern[i % len(pattern)])
            return extended
        else:
            # Truncate to target length
            return pattern[:target_length]
    
    def get_parameters(self) -> Dict[str, Any]:
        """Get parameters for drum sequence"""
        return {
            "kick_steps": len(self.kick_pattern),
            "snare_steps": len(self.snare_pattern),
            "hat_steps": len(self.hat_pattern),
        }
    
    def set_parameters(self, **kwargs) -> None:
        """Set parameters for drum sequence"""
        if 'kick_pattern' in kwargs:
            pattern = kwargs['kick_pattern']
            if isinstance(pattern, list) and all(isinstance(x, bool) for x in pattern):
                self.kick_pattern = pattern
        
        if 'snare_pattern' in kwargs:
            pattern = kwargs['snare_pattern']
            if isinstance(pattern, list) and all(isinstance(x, bool) for x in pattern):
                self.snare_pattern = pattern
        
        if 'hat_pattern' in kwargs:
            pattern = kwargs['hat_pattern']
            if isinstance(pattern, list) and all(isinstance(x, bool) for x in pattern):
                self.hat_pattern = pattern

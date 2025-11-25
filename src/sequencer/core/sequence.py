"""
Sequence class for managing steps and sequence types
"""

from typing import List, Dict, Any, Optional, Union
from dataclasses import dataclass, field
from .step import Step
from ..sequences.types import SequenceType, StandardSequenceType, EuclideanSequenceType, VectorSequenceType, DrumSequenceType


@dataclass
class Sequence:
    """Represents a sequence with steps and sequence type"""
    name: str = "Untitled Sequence"
    steps: List[Step] = field(default_factory=list)
    sequence_type: SequenceType = None
    current_step: int = 0
    total_steps: int = 16
    
    def __post_init__(self):
        """Initialize sequence with default type if none provided"""
        if self.sequence_type is None:
            self.sequence_type = StandardSequenceType()
        
        # Generate steps if none provided
        if not self.steps and self.total_steps > 0:
            self.steps = self.sequence_type.generate_steps(self.total_steps)
        
        # Ensure we have the right number of steps
        self._ensure_step_count()
    
    def _ensure_step_count(self) -> None:
        """Ensure we have the correct number of steps"""
        target_steps = self.sequence_type.get_parameters().get('step_count', self.total_steps)
        
        if len(self.steps) < target_steps:
            # Add missing steps
            for _ in range(target_steps - len(self.steps)):
                self.steps.append(Step())
        elif len(self.steps) > target_steps:
            # Remove extra steps
            self.steps = self.steps[:target_steps]
    
    def set_sequence_type(self, sequence_type: Union[str, SequenceType]) -> None:
        """Set the sequence type"""
        if isinstance(sequence_type, str):
            sequence_type = self._create_sequence_type(sequence_type)
        
        if not isinstance(sequence_type, SequenceType):
            raise TypeError("sequence_type must be a SequenceType or valid type name")
        
        self.sequence_type = sequence_type
        # Regenerate steps with new type
        self.steps = sequence_type.generate_steps(self.total_steps)
    
    def _create_sequence_type(self, type_name: str) -> SequenceType:
        """Create a sequence type from name"""
        type_map = {
            "standard": StandardSequenceType,
            "euclidean": EuclideanSequenceType,
            "vector": VectorSequenceType,
            "drum": DrumSequenceType,
        }
        
        if type_name not in type_map:
            available = ", ".join(type_map.keys())
            raise ValueError(f"Unknown sequence type: {type_name}. Available: {available}")
        
        return type_map[type_name]()
    
    def get_step(self, index: int) -> Optional[Step]:
        """Get a step by index"""
        if 0 <= index < len(self.steps):
            return self.steps[index]
        return None
    
    def set_step(self, index: int, step: Step) -> None:
        """Set a step at index"""
        if 0 <= index < len(self.steps):
            self.steps[index] = step
        else:
            raise IndexError(f"Step index {index} out of range (0-{len(self.steps)-1})")
    
    def add_step(self, step: Step = None) -> None:
        """Add a step to the sequence"""
        if step is None:
            step = Step()
        self.steps.append(step)
        self.total_steps = len(self.steps)
    
    def remove_step(self, index: int) -> None:
        """Remove a step from the sequence"""
        if 0 <= index < len(self.steps):
            self.steps.pop(index)
            self.total_steps = len(self.steps)
            # Adjust current step if needed
            if self.current_step >= self.total_steps and self.total_steps > 0:
                self.current_step = self.total_steps - 1
        else:
            raise IndexError(f"Step index {index} out of range")
    
    def clear_steps(self) -> None:
        """Remove all steps from the sequence"""
        self.steps.clear()
        self.total_steps = 0
        self.current_step = 0
    
    def next_step(self) -> int:
        """Advance to the next step and return its index"""
        if self.total_steps > 0:
            self.current_step = (self.current_step + 1) % self.total_steps
        return self.current_step
    
    def previous_step(self) -> int:
        """Move to the previous step and return its index"""
        if self.total_steps > 0:
            self.current_step = (self.current_step - 1) % self.total_steps
        return self.current_step
    
    def set_current_step(self, index: int) -> None:
        """Set the current step index"""
        if 0 <= index < self.total_steps:
            self.current_step = index
        else:
            raise IndexError(f"Step index {index} out of range (0-{self.total_steps-1})")
    
    def reset(self) -> None:
        """Reset the sequence to the beginning"""
        self.current_step = 0
    
    @property
    def is_playing(self) -> bool:
        """Whether the sequence is currently playing (simplified)"""
        return self.total_steps > 0
    
    @property
    def has_data(self) -> bool:
        """Whether the sequence has any musical data"""
        return any(step.has_data for step in self.steps)
    
    def duplicate(self) -> 'Sequence':
        """Create a duplicate of this sequence"""
        steps_copy = [step.copy() for step in self.steps]
        return Sequence(
            name=f"{self.name} Copy",
            steps=steps_copy,
            sequence_type=self.sequence_type,
            current_step=0,
            total_steps=len(steps_copy)
        )
    
    def clear_all_data(self) -> None:
        """Clear all musical data from all steps"""
        for step in self.steps:
            step.clear_notes()
            step.clear_cc()
            step.clear_pc()
    
    def set_all_enabled(self, enabled: bool) -> None:
        """Enable or disable all steps"""
        for step in self.steps:
            step.is_enabled = enabled
    
    def get_enabled_steps(self) -> List[int]:
        """Get indices of enabled steps"""
        return [i for i, step in enumerate(self.steps) if step.is_enabled]
    
    def get_step_count(self) -> int:
        """Get the current number of steps"""
        return len(self.steps)
    
    def set_step_count(self, count: int) -> None:
        """Set the number of steps"""
        if not 1 <= count <= 64:
            raise ValueError("Step count must be between 1 and 64")
        
        self.total_steps = count
        self.sequence_type.set_parameters(step_count=count)
        self.steps = self.sequence_type.generate_steps(count)
    
    def get_parameters(self) -> Dict[str, Any]:
        """Get all sequence parameters"""
        return {
            "name": self.name,
            "current_step": self.current_step,
            "total_steps": self.total_steps,
            "sequence_type": self.sequence_type.name,
            "sequence_parameters": self.sequence_type.get_parameters(),
            "has_data": self.has_data,
            "enabled_steps": len(self.get_enabled_steps())
        }
    
    def __len__(self) -> int:
        """Get the number of steps"""
        return len(self.steps)
    
    def __str__(self) -> str:
        """String representation"""
        return f"Sequence('{self.name}', {len(self.steps)} steps, type='{self.sequence_type.name}')"
    
    def __repr__(self) -> str:
        """Detailed string representation"""
        return (f"Sequence(name='{self.name}', steps={len(self.steps)}, "
                f"type={self.sequence_type!r}, current_step={self.current_step})")

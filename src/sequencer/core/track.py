"""
Track class for managing clips and device output
"""

from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field
from .device import Device
from .clip import Clip


@dataclass
class Track:
    """Represents a sequencer track with device and clips"""
    name: str = "Untitled Track"
    device: Device = None
    clips: List[Clip] = field(default_factory=list)
    
    # Track properties
    track_number: int = 0  # 0-7 for 8 tracks
    volume: float = 1.0  # 0.0-2.0
    pan: float = 0.0  # -1.0 to 1.0
    mute: bool = False
    solo: bool = False
    
    # Playback state
    current_clip_index: int = -1  # -1 means no clip playing
    is_playing: bool = False
    
    # Track type for categorization
    track_type: str = "generic"  # "drums", "bass", "synth", "generic"
    color: str = "gray"
    
    def __post_init__(self):
        """Initialize track with default device if none provided"""
        if self.device is None:
            self.device = Device.create_synthesizer(f"{self.name} Device")
        
        # Initialize with 8 empty clips if none provided
        if not self.clips:
            self.clips = [Clip.create_empty(f"Clip {i+1}") for i in range(8)]
    
    def get_clip(self, index: int) -> Optional[Clip]:
        """Get a clip by index"""
        if 0 <= index < len(self.clips):
            return self.clips[index]
        return None
    
    def set_clip(self, index: int, clip: Clip) -> None:
        """Set a clip at the specified index"""
        if not 0 <= index < 8:
            raise ValueError("Clip index must be 0-7")
        
        self.clips[index] = clip
        clip.name = f"{self.name} Clip {index + 1}"  # Update clip name
    
    def arm_clip(self, index: int) -> None:
        """Arm a clip for triggering"""
        clip = self.get_clip(index)
        if clip:
            clip.arm()
    
    def disarm_clip(self, index: int) -> None:
        """Disarm a clip"""
        clip = self.get_clip(index)
        if clip:
            clip.disarm()
    
    def trigger_clip(self, index: int) -> bool:
        """Trigger a clip to start playing"""
        clip = self.get_clip(index)
        if not clip or clip.is_empty:
            return False
        
        # Stop currently playing clip at next bar boundary
        if self.current_clip_index != -1 and self.current_clip_index != index:
            current_clip = self.get_clip(self.current_clip_index)
            if current_clip:
                current_clip.stop_at_bar_boundary()
        
        # Start the new clip
        clip.trigger()
        self.current_clip_index = index
        self.is_playing = True
        
        return True
    
    def stop_clip(self) -> None:
        """Stop the currently playing clip"""
        if self.current_clip_index != -1:
            current_clip = self.get_clip(self.current_clip_index)
            if current_clip:
                current_clip.stop()
        
        self.current_clip_index = -1
        self.is_playing = False
    
    def stop_clip_at_bar_boundary(self) -> None:
        """Schedule the current clip to stop at the next bar boundary"""
        if self.current_clip_index != -1:
            current_clip = self.get_clip(self.current_clip_index)
            if current_clip:
                current_clip.stop_at_bar_boundary()
    
    def select_clip(self, index: int) -> None:
        """Select a clip for editing"""
        # Deselect all clips first
        for clip in self.clips:
            clip.is_selected = False
        
        # Select the specified clip
        clip = self.get_clip(index)
        if clip:
            clip.is_selected = True
    
    def get_selected_clip(self) -> Optional[Clip]:
        """Get the currently selected clip"""
        for clip in self.clips:
            if clip.is_selected:
                return clip
        return None
    
    def get_armed_clips(self) -> List[Clip]:
        """Get all armed clips"""
        return [clip for clip in self.clips if clip.is_armed]
    
    def get_playing_clip(self) -> Optional[Clip]:
        """Get the currently playing clip"""
        if self.current_clip_index != -1:
            return self.get_clip(self.current_clip_index)
        return None
    
    def get_clips_with_data(self) -> List[int]:
        """Get indices of clips that contain musical data"""
        return [i for i, clip in enumerate(self.clips) if clip.has_data]
    
    def get_empty_clips(self) -> List[int]:
        """Get indices of empty clips"""
        return [i for i, clip in enumerate(self.clips) if clip.is_empty]
    
    def duplicate_clip(self, source_index: int, target_index: int) -> bool:
        """Duplicate a clip from source index to target index"""
        source_clip = self.get_clip(source_index)
        target_clip = self.get_clip(target_index)
        
        if not source_clip or not target_clip:
            return False
        
        # Create a duplicate and place it at target
        duplicated_clip = source_clip.duplicate()
        duplicated_clip.name = f"{self.name} Clip {target_index + 1}"
        self.set_clip(target_index, duplicated_clip)
        
        return True
    
    def swap_clips(self, index1: int, index2: int) -> bool:
        """Swap two clips"""
        clip1 = self.get_clip(index1)
        clip2 = self.get_clip(index2)
        
        if not clip1 or not clip2:
            return False
        
        self.clips[index1], self.clips[index2] = self.clips[index2], self.clips[index1]
        return True
    
    def clear_clip(self, index: int) -> None:
        """Clear a clip's contents"""
        clip = self.get_clip(index)
        if clip:
            clip.clear()
    
    def clear_all_clips(self) -> None:
        """Clear all clips"""
        for clip in self.clips:
            clip.clear()
        self.stop_clip()
    
    def advance_playback(self) -> None:
        """Advance track playback (called by sequencer engine)"""
        if not self.is_playing or self.current_clip_index == -1:
            return
        
        current_clip = self.get_playing_clip()
        if current_clip:
            current_clip.advance_playback()
            
            # Check if clip has stopped
            if not current_clip.is_playing:
                self.is_playing = False
                self.current_clip_index = -1
    
    def set_device(self, device: Device) -> None:
        """Set the device for this track"""
        self.device = device
    
    def connect_device(self) -> bool:
        """Connect to the track's device"""
        if self.device:
            return self.device.connect()
        return False
    
    def disconnect_device(self) -> bool:
        """Disconnect from the track's device"""
        if self.device:
            return self.device.disconnect()
        return False
    
    def set_volume(self, volume: float) -> None:
        """Set track volume"""
        if not 0.0 <= volume <= 2.0:
            raise ValueError("Volume must be 0.0-2.0")
        self.volume = volume
    
    def set_pan(self, pan: float) -> None:
        """Set track pan"""
        if not -1.0 <= pan <= 1.0:
            raise ValueError("Pan must be -1.0 to 1.0")
        self.pan = pan
    
    def toggle_mute(self) -> None:
        """Toggle mute state"""
        self.mute = not self.mute
    
    def toggle_solo(self) -> None:
        """Toggle solo state"""
        self.solo = not self.solo
    
    def get_status(self) -> Dict[str, Any]:
        """Get comprehensive track status"""
        current_clip = self.get_playing_clip()
        
        return {
            "name": self.name,
            "track_number": self.track_number,
            "track_type": self.track_type,
            "color": self.color,
            "device": self.device.name if self.device else "None",
            "volume": self.volume,
            "pan": self.pan,
            "mute": self.mute,
            "solo": self.solo,
            "is_playing": self.is_playing,
            "current_clip": self.current_clip_index + 1 if self.current_clip_index != -1 else 0,
            "total_clips": len(self.clips),
            "clips_with_data": len(self.get_clips_with_data()),
            "armed_clips": len(self.get_armed_clips()),
            "selected_clip": self.get_selected_clip().name if self.get_selected_clip() else "None"
        }
    
    @classmethod
    def create_drum_track(cls, name: str = "Drums", track_number: int = 0) -> 'Track':
        """Create a drum track with drum device and kit"""
        device = Device.create_drum_machine(f"{name} Device")
        track = cls(name=name, device=device, track_number=track_number)
        track.track_type = "drums"
        track.color = "red"
        
        # Set up drum-specific clips
        drum_clip = Clip.create_drum_clip("Drum Kit")
        track.set_clip(0, drum_clip)
        
        return track

    @classmethod
    def create_melodic_track(cls, name: str = "Melodic", track_number: int = 2) -> 'Track':
        """Create a melodic track"""
        device = Device.create_synthesizer(f"{name} Device", channel=2)
        track = cls(name=name, device=device, track_number=track_number)
        track.track_type = "melodic"
        track.color = "green"
        
        return track
    
    def __str__(self) -> str:
        """String representation"""
        status = []
        if self.is_playing:
            status.append("playing")
        if self.mute:
            status.append("muted")
        if self.solo:
            status.append("soloed")
        
        status_str = f" ({', '.join(status)})" if status else ""
        device_name = self.device.name if self.device else "No Device"
        return f"Track {self.track_number}: '{self.name}' -> {device_name}{status_str}"
    
    def __repr__(self) -> str:
        """Detailed string representation"""
        return (f"Track(name='{self.name}', track_number={self.track_number}, "
                f"device={self.device!r}, clips={len(self.clips)})")

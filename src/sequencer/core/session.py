"""
Session class for the complete sequencer state
"""

from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field, asdict
from datetime import datetime
import json
from .track import Track
from .root import Root
from .scale import Scale


@dataclass
class SessionSettings:
    """Settings for the sequencer session"""
    metronome_enabled: bool = True
    metronome_volume: float = 0.5
    quantize_strength: float = 0.8
    swing_amount: float = 0.0
    lookahead_time: float = 0.1  # Seconds for MIDI scheduling
    midi_clock_enabled: bool = True
    recording_mode: str = "overdub"  # "overdub", "replace", "capture"
    auto_save_enabled: bool = True
    auto_save_interval: int = 300  # Seconds
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert settings to dictionary for serialization"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SessionSettings':
        """Create settings from dictionary"""
        return cls(**data)


@dataclass
class Session:
    """Main session class that contains all sequencer state"""
    name: str = "Untitled Session"
    tracks: List[Track] = field(default_factory=list)
    root: Root = field(default_factory=lambda: Root("C"))
    scale: Scale = field(default_factory=lambda: Scale("major", Root("C")))
    tempo: int = 120  # 30-300 BPM
    
    # Session metadata
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    modified_at: str = field(default_factory=lambda: datetime.now().isoformat())
    version: str = "1.0"
    
    # Session settings
    settings: SessionSettings = field(default_factory=SessionSettings)
    
    # Session state
    is_playing: bool = False
    is_recording: bool = False
    current_bar: int = 1
    current_beat: int = 1
    loop_enabled: bool = False
    loop_start: int = 1
    loop_end: int = 16
    
    def __post_init__(self):
        """Initialize session with default tracks if none provided"""
        # Create default tracks if none provided
        if not self.tracks:
            self._create_default_tracks()
        
        # Update modified time
        self.modified_at = datetime.now().isoformat()
    
    def _create_default_tracks(self) -> None:
        """Create default tracks for a new session"""
        # Track 0: Drums
        drum_track = Track.create_drum_track("Drums", 0)
        self.tracks.append(drum_track)
        
        # Track 1: Melodic
        melody_track = Track.create_melodic_track("Synth", 2)
        self.tracks.append(melody_track)
        
        # Initialize remaining tracks as empty
        for i in range(3, 8):
            track = Track(f"Track {i+1}", track_number=i)
            self.tracks.append(track)
    
    def get_track(self, index: int) -> Optional[Track]:
        """Get a track by index"""
        if 0 <= index < len(self.tracks):
            return self.tracks[index]
        return None
    
    def set_track(self, index: int, track: Track) -> None:
        """Set a track at the specified index"""
        if not 0 <= index < 8:
            raise ValueError("Track index must be 0-7")
        
        track.track_number = index
        self.tracks[index] = track
    
    def add_track(self, track: Track) -> bool:
        """Add a new track if less than 8 tracks exist"""
        if len(self.tracks) >= 8:
            return False
        
        track.track_number = len(self.tracks)
        self.tracks.append(track)
        return True
    
    def remove_track(self, index: int) -> bool:
        """Remove a track"""
        if not 0 <= index < len(self.tracks):
            return False
        
        self.tracks.pop(index)
        # Renumber remaining tracks
        for i, track in enumerate(self.tracks):
            track.track_number = i
        
        return True
    
    def get_active_tracks(self) -> List[Track]:
        """Get tracks that are not muted"""
        return [track for track in self.tracks if not track.mute]
    
    def get_soloed_tracks(self) -> List[Track]:
        """Get tracks that are soloed"""
        return [track for track in self.tracks if track.solo]
    
    def start_sequencer(self) -> None:
        """Start the sequencer playback"""
        self.is_playing = True
        for track in self.get_playing_tracks():
            track.is_playing = True
    
    def stop_sequencer(self) -> None:
        """Stop the sequencer playback"""
        self.is_playing = False
        for track in self.tracks:
            track.is_playing = False
            track.stop_clip()
    
    def get_playing_tracks(self) -> List[Track]:
        """Get tracks that should be playing (respecting mute/solo)"""
        soloed_tracks = self.get_soloed_tracks()
        if soloed_tracks:
            return soloed_tracks
        
        return self.get_active_tracks()
    
    def toggle_record(self) -> None:
        """Toggle recording mode"""
        self.is_recording = not self.is_recording
    
    def set_tempo(self, tempo: int) -> None:
        """Set the tempo (30-300 BPM)"""
        if not 30 <= tempo <= 300:
            raise ValueError("Tempo must be between 30 and 300 BPM")
        self.tempo = tempo
    
    def set_root(self, root: Root) -> None:
        """Set the root note for the session"""
        self.root = root
        # Update scale to use new root
        self.scale = Scale(self.scale.name, root)
    
    def set_scale(self, scale_name: str) -> None:
        """Set the scale for the session"""
        self.scale = Scale(scale_name, self.root)
    
    def set_loop_region(self, start_bar: int, end_bar: int) -> None:
        """Set the loop region"""
        if not 1 <= start_bar <= end_bar:
            raise ValueError("Start bar must be <= end bar and both >= 1")
        
        self.loop_start = start_bar
        self.loop_end = end_bar
    
    def advance_playback(self) -> None:
        """Advance the session playback (called by engine)"""
        if not self.is_playing:
            return
        
        # Advance all tracks
        for track in self.get_playing_tracks():
            track.advance_playback()
        
        # Advance session position
        self._advance_position()
        
        # Handle looping
        if self.loop_enabled and self.current_bar > self.loop_end:
            self.current_bar = self.loop_start
    
    def _advance_position(self) -> None:
        """Advance the current position (simplified 4/4 time)"""
        self.current_beat += 1
        if self.current_beat > 4:
            self.current_beat = 1
            self.current_bar += 1
    
    def connect_all_devices(self) -> Dict[str, bool]:
        """Connect to all track devices"""
        results = {}
        for track in self.tracks:
            results[track.name] = track.connect_device()
        return results
    
    def disconnect_all_devices(self) -> Dict[str, bool]:
        """Disconnect from all track devices"""
        results = {}
        for track in self.tracks:
            results[track.name] = track.disconnect_device()
        return results
    
    def save_to_file(self, file_path: str) -> bool:
        """Save session to JSON file"""
        try:
            session_dict = self.to_dict()
            with open(file_path, 'w') as f:
                json.dump(session_dict, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving session: {e}")
            return False
    
    def load_from_file(self, file_path: str) -> bool:
        """Load session from JSON file"""
        try:
            with open(file_path, 'r') as f:
                session_dict = json.load(f)
            
            # Update modified time
            session_dict['modified_at'] = datetime.now().isoformat()
            
            # This would need proper implementation with from_dict methods
            # For now, just return True to indicate success
            return True
        except Exception as e:
            print(f"Error loading session: {e}")
            return False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert session to dictionary for serialization"""
        return {
            "name": self.name,
            "tempo": self.tempo,
            "created_at": self.created_at,
            "modified_at": self.modified_at,
            "version": self.version,
            "root": {"name": self.root.name},
            "scale": {"name": self.scale.name, "root": {"name": self.scale.root.name}},
            "settings": self.settings.to_dict(),
            "is_playing": self.is_playing,
            "is_recording": self.is_recording,
            "current_bar": self.current_bar,
            "current_beat": self.current_beat,
            "loop_enabled": self.loop_enabled,
            "loop_start": self.loop_start,
            "loop_end": self.loop_end,
            # Track serialization would need to be implemented
            "tracks": [track.name for track in self.tracks]
        }
    
    def get_session_info(self) -> Dict[str, Any]:
        """Get comprehensive session information"""
        playing_tracks = len(self.get_playing_tracks())
        soloed_tracks = len(self.get_soloed_tracks())
        muted_tracks = len([t for t in self.tracks if t.mute])
        
        return {
            "name": self.name,
            "tempo": self.tempo,
            "root": str(self.root),
            "scale": str(self.scale),
            "total_tracks": len(self.tracks),
            "playing_tracks": playing_tracks,
            "soloed_tracks": soloed_tracks,
            "muted_tracks": muted_tracks,
            "is_playing": self.is_playing,
            "is_recording": self.is_recording,
            "current_position": f"Bar {self.current_bar}, Beat {self.current_beat}",
            "loop_enabled": self.loop_enabled,
            "loop_region": f"{self.loop_start}-{self.loop_end}",
            "created": self.created_at,
            "modified": self.modified_at,
            "version": self.version
        }
    
    @classmethod
    def create_default_session(cls) -> 'Session':
        """Create a default session with typical setup"""
        session = cls(
            name="Default Session",
            tempo=120,
            root=Root("C"),
            scale=Scale("major", Root("C"))
        )
        return session
    
    def __str__(self) -> str:
        """String representation"""
        status = []
        if self.is_playing:
            status.append("playing")
        if self.is_recording:
            status.append("recording")
        
        status_str = f" ({', '.join(status)})" if status else ""
        return f"Session '{self.name}' - {self.tempo} BPM - {self.scale}{status_str}"
    
    def __repr__(self) -> str:
        """Detailed string representation"""
        return (f"Session(name='{self.name}', tempo={self.tempo}, "
                f"tracks={len(self.tracks)}, scale={self.scale!r})")

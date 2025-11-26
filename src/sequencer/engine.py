"""
Sequencer Engine - Handles real-time playback and MIDI scheduling
"""

import time
import threading
from typing import List, Optional, Callable
from .core.session import Session
from .core.port import MidiMessage, MidiMessageType


class SequencerEngine:
    """Real-time sequencer engine for playback and MIDI scheduling"""
    
    def __init__(self, session: Session):
        self.session = session
        self.is_running = False
        self.is_playing = False
        self._thread = None
        self._callbacks: List[Callable] = []
        self._tempo = 120  # BPM
        self._step_duration = 0.25  # seconds per 16th note at 120 BPM
        
        # Playback state
        self._current_step = 0
        self._steps_per_bar = 16  # 16th notes
        self._bars_played = 0
        self._target_bars = 0
        
    def set_tempo(self, bpm: int) -> None:
        """Set the tempo in BPM"""
        if not 30 <= bpm <= 300:
            raise ValueError("Tempo must be between 30 and 300 BPM")
        
        self._tempo = bpm
        # Calculate step duration (16th notes)
        self._step_duration = 60.0 / bpm / 4.0  # 4 16th notes per beat
    
    def add_callback(self, callback: Callable) -> None:
        """Add a callback for each step"""
        self._callbacks.append(callback)
    
    def start(self, bars: int = 0) -> None:
        """Start playback for specified number of bars (0 = infinite)"""
        if self.is_running:
            return
        
        self.is_running = True
        self.is_playing = True
        self._target_bars = bars
        self._bars_played = 0
        self._current_step = 0
        
        # Start playback thread
        self._thread = threading.Thread(target=self._playback_loop, daemon=True)
        self._thread.start()
        
        # Start session
        self.session.start_sequencer()
    
    def stop(self) -> None:
        """Stop playback"""
        self.is_running = False
        self.is_playing = False
        
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.0)
        
        # Stop session
        self.session.stop_sequencer()
    
    def _playback_loop(self) -> None:
        """Main playback loop"""
        last_time = time.time()
        
        while self.is_running:
            current_time = time.time()
            elapsed = current_time - last_time
            
            if elapsed >= self._step_duration:
                self._process_step()
                last_time = current_time
                
                # Check if we've played the target number of bars
                if self._target_bars > 0 and self._bars_played >= self._target_bars:
                    break
            
            # Small sleep to prevent CPU spinning
            time.sleep(0.001)
        
        self.is_running = False
        self.is_playing = False
    
    def _process_step(self) -> None:
        """Process one step of playback"""
        # Process all tracks
        for track in self.session.get_playing_tracks():
            self._process_track_step(track)
        
        # Advance to next step
        self._current_step = (self._current_step + 1) % self._steps_per_bar
        
        # Check bar boundary
        if self._current_step == 0:
            self._bars_played += 1
            self.session.current_bar += 1
            
            # Update session position
            if self.session.current_beat >= 4:
                self.session.current_beat = 1
            else:
                self.session.current_beat += 1
        
        # Call callbacks
        for callback in self._callbacks:
            try:
                callback(self._current_step, self._bars_played)
            except Exception as e:
                print(f"Error in sequencer callback: {e}")
    
    def _process_track_step(self, track) -> None:
        """Process one step for a specific track"""
        if not track.is_playing or track.current_clip_index == -1:
            return
        
        # Get current clip
        clip = track.get_playing_clip()
        if not clip or not clip.is_playing:
            return
        
        # Get sequence step
        sequence = clip.sequence
        if self._current_step >= len(sequence.steps):
            return
        
        step = sequence.get_step(self._current_step)
        if not step or not step.is_enabled:
            return
        
        # Process notes in the step
        for note in step.notes:
            # Send note on
            if track.device:
                track.device.send_note_on(note.pitch, note.velocity, track.device.midi_channel)
        
        # If this is the last step for notes that should turn off, handle note off
        # This is simplified - real implementation would track note durations
        if self._current_step == len(sequence.steps) - 1:
            for note in step.notes:
                if note.is_enabled and track.device:
                    track.device.send_note_off(note.pitch, 0, track.device.midi_channel)
        
        # Advance clip playback
        clip.advance_playback()
    
    def get_status(self) -> dict:
        """Get engine status"""
        return {
            "is_running": self.is_running,
            "is_playing": self.is_playing,
            "tempo": self._tempo,
            "current_step": self._current_step,
            "bars_played": self._bars_played,
            "step_duration": self._step_duration,
            "target_bars": self._target_bars
        }


class MidiClock:
    """MIDI clock generator for tempo synchronization"""
    
    def __init__(self, bpm: int = 120):
        self.bpm = bpm
        self._clock_interval = 60.0 / bpm / 24.0  # 24 PPQ (pulses per quarter note)
        self._running = False
        self._thread = None
    
    def start(self, output_port) -> None:
        """Start MIDI clock output"""
        if self._running:
            return
        
        self._running = True
        self._thread = threading.Thread(target=self._clock_loop, args=(output_port,), daemon=True)
        self._thread.start()
    
    def stop(self) -> None:
        """Stop MIDI clock output"""
        self._running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.0)
    
    def _clock_loop(self, output_port) -> None:
        """MIDI clock output loop"""
        while self._running:
            # Send MIDI clock tick (0xF8)
            clock_message = MidiMessage(
                message_type=MidiMessageType.TIMING_CLOCK,
                channel=None,
                data1=0,
                data2=0,
                timestamp=time.time()
            )
            
            if output_port:
                output_port.send_message(clock_message)
            
            time.sleep(self._clock_interval)
    
    def set_bpm(self, bpm: int) -> None:
        """Update BPM and recalculate interval"""
        self.bpm = bpm
        self._clock_interval = 60.0 / bpm / 24.0

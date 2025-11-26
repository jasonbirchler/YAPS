# YAPS Real MIDI Device Testing

This test suite verifies that the YAPS sequencer works correctly with real MIDI devices connected via USB.

## Quick Start

### Option 1: Use the launcher (recommended)
```bash
cd /home/patch/YAPS
./tests/run_midi_test.py
```

### Option 2: Run the test directly
```bash
cd /home/patch/YAPS
./tests/test_real_midi_sequencer.py
```

### Option 3: Manual activation
```bash
cd /home/patch/YAPS
source venv/bin/activate
python tests/test_real_midi_sequencer.py
deactivate  # When done
```

## What the Test Does

The test performs the following steps:

1. **MIDI Port Discovery**
   - Scans for available USB MIDI devices
   - Lists all discovered output ports
   - Lets you select which device to use

2. **Session Creation**
   - Creates a test session with C major scale
   - Sets up a melodic track with a connected device
   - Creates a clip with one bar of 16th note steps

3. **C Major Scale Sequence**
   - Plays notes: C4, D4, E4, F4, G4, A4, B4, C5
   - One note per step for 8 steps, then rests for 8 steps
   - Each note plays for one 16th note duration

4. **Playback Testing**
   - Plays the sequence 4 times (4 bars total)
   - Sends real MIDI messages to your connected device
   - Shows real-time progress with note names
   - Runs at 120 BPM by default

5. **Individual Note Test**
   - Tests each note of the C major scale individually
   - Verifies basic MIDI output functionality
   - Helps isolate any device-specific issues

## Requirements

- USB MIDI device connected and recognized by your OS
- Dependencies installed: `pip install -e .`
- Virtual environment activated (the scripts will do this automatically)
- Python 3.9 or higher

**Note:** The test scripts are configured to use the virtual environment at `/home/patch/YAPS/venv/bin/python3`. If your virtual environment is in a different location, you may need to modify the shebang lines in the script files.

## Expected Output

You should see:
```
🎵 YAPS Sequencer - Real MIDI Device Test
============================================================
=== MIDI Port Discovery ===
Scanning for available MIDI devices...
✓ Found X MIDI port(s)

Available MIDI Port:
1. Your Device Name (Manufacturer) - Your Model
   Device ID: X

✓ Selected port: Your Device Name
✓ Created session: MIDI Test Session
✓ Created track: C Major Test Track
✓ Created clip with C major scale: C Major Scale Clip
✓ Armed clip for playback
✓ Added MIDI port to device: Test MIDI Device - Your Device Name
Opening MIDI port...
✓ MIDI port opened successfully

=== Individual Note Test ===
Playing C4 (pitch=60)...
Playing D4 (pitch=62)...
...
✓ Individual note test completed!

=== Running Playback Test ===
This test will:
1. Play the C major scale sequence 4 times (4 bars)
2. Send MIDI notes to your connected device
3. Show real-time progress
Press Ctrl+C to stop early

Starting playback at 120 BPM...
Expected duration: ~8.0 seconds

Bar 1, Step  1 - Playing C4 (pitch=60, vel=100)
Bar 1, Step  2 - Playing D4 (pitch=62, vel=100)
...
✓ Playback test completed successfully!

🎉 All tests passed! Your sequencer is working with real MIDI devices.
```

## Troubleshooting

### No MIDI ports found
- Check that your USB MIDI device is connected
- Verify the device is recognized by your operating system
- Ensure drivers are installed if required
- Some devices require enabling "MIDI" mode in their settings

### Test fails during playback
- Check that your MIDI device can receive MIDI input
- Verify the device is set to the correct MIDI channel (default is channel 1)
- Some devices may have latency - this is normal
- Try adjusting the tempo if timing seems off

### No sound from device
- This test only sends MIDI messages, not audio
- Make sure your device/synthesizer is producing sound
- Check device volume and muting settings
- Verify the device is set to the right program/sound

### Permission issues (Linux)
- You may need to add your user to the `audio` group:
  ```bash
  sudo usermod -a -G audio $USER
  ```
- Log out and back in for changes to take effect

## Advanced Usage

After the basic test passes, you can:
1. Modify the test to try different scales and tempos
2. Create more complex sequences with multiple tracks
3. Test different clip types (oneshot, gate, loop)
4. Experiment with velocity and timing variations
5. Test MIDI input if your device supports it

## Technical Details

- Uses the `pimidipy` library for cross-platform MIDI communication
- Runs real-time playback in a separate thread
- Handles MIDI timing with millisecond precision
- Supports both input and output MIDI devices
- Graceful shutdown with Ctrl+C handling

## Clean Exit

The test handles Ctrl+C gracefully and will:
1. Stop the sequencer engine
2. Close MIDI ports
3. Disconnect session devices
4. Exit cleanly

No manual cleanup required!

#!/home/patch/YAPS/venv/bin/python3
"""
Launch script for YAPS Real MIDI Device Testing

This script provides an easy way to run the sequencer tests with real MIDI devices.
"""

import sys
import os
import subprocess

def main():
    """Launch the MIDI sequencer test"""
    
    print("🎵 YAPS Sequencer - Real MIDI Device Test Launcher")
    print("=" * 60)
    
    test_script = os.path.join(os.path.dirname(__file__), 'test_real_midi_sequencer.py')
    
    if not os.path.exists(test_script):
        print(f"❌ Test script not found: {test_script}")
        return 1
    
    print(f"Running test script: {test_script}")
    print("\nMake sure your USB MIDI devices are connected before continuing!")
    print("Press Enter to start the test, or Ctrl+C to cancel...")
    
    try:
        input()
    except KeyboardInterrupt:
        print("\nTest cancelled by user.")
        return 0
    
    # Run the test script with the correct Python interpreter
    venv_python = os.path.join(os.path.dirname(__file__), '..', 'venv', 'bin', 'python3')
    if not os.path.exists(venv_python):
        venv_python = sys.executable  # Fallback to current interpreter
    
    try:
        result = subprocess.run([venv_python, test_script], check=False)
        return result.returncode
    except Exception as e:
        print(f"❌ Error running test script: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())

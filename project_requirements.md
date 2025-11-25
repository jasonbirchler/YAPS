# Python Sequencer Project Requirements

I would like to build a clip-based MIDI sequencer written in Python. The sequencer should be able to be controlled via a MIDI controller, or a GUI. The GUI will also be written in Python. The sequemcer is able to send and receive MIDI messages to and from other devices. The sequencer should be able to save and load sessions.

The sequencer has a maximum of 8 tracks. Each track has a hardware device and up to 8 clips. The clips contain the MIDI data that will be sent to the device. Only 1 clip per track can be active at a time. Therefore, at most 8 clips can play simultaneously. Starting a clip will stop the currently playing clip on the same track at the beginning of the next bar.

MIDI communication should be handled by the [pimidipy](https://blokas.io/pimidi/docs/pimidipy/) library.

A session contains metadata associated to the sequencer such that the user can save and load the metadata.

Below is a high level data model for the classes that make up the sequencer. There will likely be more classes and attributes than what is listed below.

## Classes

- session
    - has up to 8 tracks
    - has a root
    - has a scale
    - has a tempo (INT 30-300)
    - has settings
- track
    - has a device
    - has 8 clips
- device
    - has MIDI port(s)
    - has MIDI channel (0-15)
    - has CC Map
- clip
    - has a type (ONESHOT, LOOP, GATE)
    - has a sequence
- sequence
    - has steps (1 - 64)
    - has a type (e.g. standard, euclidian, vector, drum)
- step
    - has notes
    - length (musical division)
    - has CCs
    - has PCs
- sequence type
    - has a name
    - has attributes
- note
    - has pitch
    - has velocity
    - has aftertouch messages
- root
    - has a name (i.e. C, C#, D, etc.)
- scale
    - has a name (i.e. major, minor, etc.)
    - has a list of notes
- port
    - has a direction (INPUT/OUTPUT)
    - has a device
- CC map
    - has a list of CC Sections
- CC Section
    - has a name
    - has a list of CCs
- CC
    - has a name
    - has a value
- PC
    - has a name
    - has a value

- mode
    - has a name
    - has a list of pages
- page
    - has a name
    - has a list of controls
- control
    - has a name
    - has a type (e.g. button, encoder, etc.)
    - has a value
    - has a state

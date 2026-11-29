# BeatBox – MicroPython MIDI Step Sequencer

**BeatBox** is a 5-track MIDI step sequencer built for MicroPython, featuring a responsive graphical interface on a 240x240 ST7789 display and a 3-button navigation system.

---

## Features

* **5 Instrument Tracks:** Control up to 5 simultaneous drum/percussion channels mapped to standard GM MIDI notes.
* **Switchable Step Resolution:** Toggle seamlessly between **4-step** and **16-step** patterns with automatic grid alignment (grouped in 4-beat subdivisions).
* **Real-Time BPM Control:** Adjust the tempo on the fly while playing or stopped.
* **Context-Aware UI:** A dynamic bottom help bar updates its labels (`- / +`, `4/16`, `On/Off`, `< / >`) based on the currently selected row.
* **Visual Playback Cursor:** A real-time playhead indicator tracks the active step across the grid.

---

## Hardware Requirements

* **Microcontroller:** MicroPython-compatible board (e.g., Raspberry Pi Pico, ESP32).
* **Display:** 240x240 SPI TFT display with **ST7789** driver.
* **Controls:** 3 push buttons (`Left`, `Middle / Down`, `Right`).
* **MIDI Output:** UART MIDI interface (31250 baud) or USB-MIDI bridge.

---

## Controls & Navigation

The interface uses a 3-button layout paired with a dynamic help bar at the bottom of the screen:

| Cursor Position | Left Button | Middle Button | Right Button |
| :--- | :---: | :---: | :---: |
| **Instrument Name (Col 0)** | — | Move Down (`v`) | Enter Step Grid (`>`) |
| **Step Grid (Cols 1–16)** | Move Left (`<`) | Toggle Step (`On/Off`) | Move Right (`>`) |
| **BPM Row** | Decrease BPM (`-`) | Move Down (`v`) | Increase BPM (`+`) |
| **Grid Mode Row** | — | Move Down (`v`) | Toggle `4 / 16` Steps |
| **Run / Transport Row** | — | Move Down (`v`) | Start / Stop (`On/Off`) |

---

## Installation & Usage

1. Flash **MicroPython** onto your microcontroller along with the `st7789` display driver (`st7789py` or C-driver with `framebuf` support).
2. Verify the SPI, button GPIO, and UART MIDI pin definitions at the top of `st7789_Beatbox.py` to match your wiring.
3. Upload `st7789_Beatbox.py` to your board and run it (or rename it to `main.py` for standalone boot).

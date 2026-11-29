# BeatBox – MicroPython MIDI Step Sequencer

**BeatBox** is a 5-track MIDI step sequencer built for MicroPython, featuring a responsive graphical interface on a 240x240 ST7789 display and a 3-button navigation system.

---

## Features

* **5 Instrument Tracks:** Control up to 5 simultaneous drum/percussion channels mapped to standard GM MIDI notes.
* **Switchable Step Resolution:** Toggle seamlessly between **4-step** and **16-step** patterns with automatic grid alignment (grouped in 4-beat subdivisions).
* **Real-Time BPM Control:** Adjust the tempo on the fly while playing or stopped.
* **Context-Aware UI:** A dynamic bottom help bar updates its labels (`- / +`, `4/16`, `On/Off`, `< / >`) based on the currently selected row.
* **Visual Playback Cursor:** A real-time playhead indicator tracks the active step across the grid.
* **Open-Hardware Friendly:** Ready out-of-the-box for **uCompute + uCompute-Studio**, and easily reproducible on a solderless breadboard using a standard **Raspberry Pi Pico / Pico 2**.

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

## 🎛 Customizing Instruments & MIDI Channel

You can easily adapt **BeatBox** to trigger different General MIDI drum sounds, melodic notes, or another MIDI channel directly at the top of `st7789_Beatbox.py`:

```python
# --- MIDI CONFIGURATION (Channel 10 = GM Percussion) ---
MIDI_NOTE_ON = 0x99   # Note On on Channel 10 (0x90 to 0x9F for Ch 1–16)
MIDI_NOTE_OFF = 0x89  # Note Off on Channel 10 (0x80 to 0x8F for Ch 1–16)
VELOCITE = 100        # Note velocity (0 to 127)

# General MIDI Notes: Kick=36, Snare=38, Clap=39, Closed HH=42, Open HH=46
NOTES_MIDI = [36, 38, 39, 42, 46]

# Display labels (4 characters max per item)
Menu_Items = ["Kick", "Snar", "Clap", "HHat", "OHat"]
```

* **Change the MIDI Channel:** Update `MIDI_NOTE_ON` (`0x90` + channel index `0–15`) and `MIDI_NOTE_OFF` (`0x80` + channel index `0–15`). For example, use `0x90` / `0x80` for **Channel 1** or keep `0x99` / `0x89` for **Channel 10**.
* **Change the MIDI Notes:** Edit the 5 note numbers in `NOTES_MIDI` to match your target synthesizer or drum map.
* **Update the Menu Labels:** Remember to update `Menu_Items` so the on-screen names match your new instruments. **Keep each label to a maximum of 4 characters** (e.g., `"Kick"`, `"Snar"`, `"Tom1"`, `"Bass"`) so the text does not overlap the step grid.

---

## 🚀 Installation & Usage

1. Ensure **MicroPython** is flashed onto your board with a compatible `st7789` display driver (`st7789py` or C-driver supporting `framebuf`).
2. Plug **uCompute-Studio** onto your **uCompute** board (or wire `5V`, `GND`, `3V3`, and `GP00` to your standalone **Raspberry Pi Pico**).
3. Connect a MIDI cable from **uCompute-Studio `MIDI-OUT`** to any hardware synthesizer, drum machine, or sound module (such as a General MIDI / Roland MT-32 module).
4. Upload `st7789_Beatbox.py` to your board and run it (or rename it to `main.py` to launch automatically at power-up).

## 📜 License

Part of the **[uCompute Ecosystem](https://github.com/JPMichon/uCompute_Studio)**, released under the **Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0)** license.

# 🎶 MusicalBox – Real-Time MIDI Accompaniment & Generative Band Engine

**MusicalBox** is an interactive, data-driven MIDI backing band and ambient music generator built for the **[uCompute-Studio](https://github.com/JPMichon/uCompute_Studio)** expansion board and the **uCompute Ecosystem** (`uCompute` / `µCompute Junior`). 

Instead of playing static MIDI files, **MusicalBox** composes and performs live 4-part arrangements (Bass, Chords/Accompaniment, Drums, and Expressive Soloist) in real time over hardware **MIDI OUT**, complete with introductions, harmonic cadences, drum fills, and a **Mode Random** jukebox that seamlessly transitions between styles every 2 to 3 minutes.

---

## 📂 Project Files

* **`MusicalBox.py`**: Core real-time rhythm/solo engine, MIDI message & SysEx controller, ST7789 240×240 UI renderer, and analog button navigation handler.
* **`styles_db.py`**: Self-contained musical database containing chords, harmonic progressions, scales, and 16 complete style definitions. The UI menu automatically reads `STYLES` from this file—no changes to `MusicalBox.py` are needed when adding new genres.

---

## ✨ Key Features

* **16 Built-In Musical Styles + Random Mode:**
  * *Smooth Jazz, Bossa Nova, Piano Jazz, Funk Fusion, Blues, Lo-Fi Chill, Reggae Dub, Piano Baroque, Krautrock, New Age, Synthwave 80s, Soft Rock, Celtique, Rock, Heavy Metal, Bossa Lounge*
  * **`Mode Random`**: Automatically generates a 2–3 minute performance with organic tempo drift (`±8%` to `20%`), plays an ending cadence, and transitions smoothly to a new random style.
* **4-Channel General MIDI Architecture:**
  * **Channel 2 (MIDI Ch 1):** Bassline (`plaque`, walking bass, octave jumps, or Berlin-school synth sequence).
  * **Channel 3 (MIDI Ch 2):** Accompaniment (`plaque`, `alberti` arpeggio, `power_chord` with palm-mute, `riff_fuzz`, `berlin_seq`, or asymmetric `loop_5`).
  * **Channel 10 (MIDI Ch 9):** Multi-track GM Percussion with dynamic strong/weak beat velocities, count-in intros, crash accents, and drum breaks (`solo_batterie`).
  * **Channel 4 (MIDI Ch 3):** Generative Soloist switching between `lyrique`, `veloce`, `arpège_accord`, `baroque` trills, and `loop` riffs with expressive pitch-bend glissandos.
* **Universal Hardware Compatibility:** Supports both **µCompute Junior** (`IS_Junior = True`) and **uCompute / uCompute2** (`IS_Junior = False`), and can be wired on a breadboard with a standard **Raspberry Pi Pico / Pico 2**.

---

## 🔧 Hardware Setup & Pinout

### Board Variant Toggle (`MusicalBox.py`)
At the top of `MusicalBox.py`, set `IS_Junior` according to your board:
```python
IS_Junior = True   # True for µCompute Junior (no BL pin), False for uCompute / uCompute2 (BL on GP06)
```

### Default GPIO Mapping

| Function | RP2040 / RP2350 GPIO | Target Module / Pin | Notes |
| :--- | :---: | :---: | :--- |
| **MIDI OUT (TX)** | **GP00** | **uCompute-Studio `H1` (GP00)** | 31,250 baud UART0 TX |
| **Display SCK** | **GP02** | ST7789 SPI0 SCK | 40 MHz SPI clock |
| **Display MOSI** | **GP03** | ST7789 SPI0 MOSI | Display data |
| **Display RESET** | **GP04** | ST7789 RES | Hardware reset |
| **Display DC** | **GP05** | ST7789 DC | Data / Command |
| **Display Backlight** | **GP06** | ST7789 BL | Used when `IS_Junior = False` |
| **3-Button Ladder** | **GP26 (ADC0)** | Analog Resistor Buttons | `Up` (<7000), `Select` (<12000), `Down` (<16000) |

---

## 🎮 Controls & Navigation

The 240×240 IPS display features a scrollable style selector (6 visible rows at a time) controlled via the 3 onboard buttons:

| State | Up Button | Select (Middle) Button | Down Button |
| :--- | :---: | :---: | :---: |
| **Style Menu** | Scroll Up (`Haut`) | Start Selected Style (`Play`) | Scroll Down (`Bas`) |
| **Playing (`EN LECTURE`)** | Stop Playback & Reset Synth | Stop Playback & Reset Synth | Stop Playback & Reset Synth |

*(Pressing any button during playback immediately stops the current groove, sends `All Notes Off` across all 16 MIDI channels, resets pitch bends/controllers, and returns to the menu.)*

---

## 🎼 Adding Your Own Styles (`styles_db.py`)

`MusicalBox.py` dynamically builds its menu from the keys of the `STYLES` dictionary in `styles_db.py`. To add a new style:

1. Open **`styles_db.py`** (which includes a full step-by-step French guide and General MIDI instrument cheat sheet in its header comments).
2. Define your chords and chord progressions (or reuse existing ones like `GRILLES_JAZZ` or `GRILLES_ROCK`).
3. Add a new entry to `STYLES = { ... }` (keep the display name to **13 characters max** so it fits cleanly on screen):

```python
"My New Style": {
    "tempo": (0.18, 0.18),          # Eighth-note duration in sec (strong, weak beat; equal = straight, unequal = swing)
    "basse": 33,                    # GM Bass patch (Channel 1)
    "acc": 4,                       # GM Accompaniment patch (Channel 2)
    "solistes": (66, 11, 24),       # Tuple of GM Solo patches randomly selected (Channel 3)
    "vol_solo": 95,                 # Soloist target volume (0–127)
    "grilles": GRILLES_JAZZ,        # Chord progression list
    "densite_solo": 0.45,           # Solo note density (0.0 to 1.0)
    "batterie": (                   # GM Drum tracks on Channel 9: (Note, (Eighth_Notes_0_to_7), Strong_Vel, Weak_Vel)
        (42, (0, 1, 2, 3, 4, 5, 6, 7), 60, 40),
        (36, (0, 4), 85, 80),
        (38, (2, 6), 90, 90)
    ),
    "basse_pat": (0, None, None, None, 7, None, None, None),
    "acc_mode": "plaque",           # "plaque", "alberti", "power_chord", "riff_fuzz", "berlin_seq", or "loop_5"
    "acc_croches": (0, 3),
}
```

---

## 🚀 Installation & Usage

1. Flash **MicroPython** onto your board with `st7789` and `framebuf2` libraries installed.
2. Attach **uCompute-Studio** to your **uCompute / µCompute Junior** (or wire `5V`, `GND`, `3V3`, and `GP00` to your standalone **Raspberry Pi Pico**).
3. Connect **uCompute-Studio `MIDI-OUT`** to a General MIDI sound module, synthesizer, or DAW.
4. Upload **both** `MusicalBox.py` and `styles_db.py` to the root of your microcontroller.
5. Run `MusicalBox.py` (or rename it to `main.py` for standalone boot).

---

## 📜 License

Part of the **[uCompute Ecosystem](https://github.com/JPMichon/uCompute_Studio)**, released under the **Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0)** license.

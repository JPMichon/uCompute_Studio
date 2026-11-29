# 🎶 MusicalBox – Real-Time MIDI Accompaniment & Generative Band Engine

**MusicalBox** is an interactive, data-driven MIDI backing band and ambient music generator built for the **[uCompute-Studio](https://github.com)** expansion board and the **uCompute Ecosystem** (`uCompute` / `µCompute Junior`).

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

Both the on-screen menu and the MIDI playback engine read **`styles_db.py`** dynamically. You can create new styles without modifying a single line of `MusicalBox.py` by following these 3 steps:

### Step 1: Define Your Chords *(Optional if reusing an existing progression)*
Each chord is defined as a 3-element tuple:
```python
ChordName = (Root_Bass_Note, (Acc_Note1, Acc_Note2, Acc_Note3, Acc_Note4), (Solo_Target_Notes...))
```
* **`Root_Bass_Note`**: Low reference MIDI note for the bassline (e.g., `36` = C2, `33` = A1, `28` = E1).
* **4-Note Tuple**: The 4 chord voicings played by the accompaniment track (MIDI Channel 2).
* **Target Notes Tuple**: Preferred harmonic tones the soloist (MIDI Channel 3) resolves to.

### Step 2: Create a Chord Progression (`GRILLES`)
Group your chords into one or more progressions *(don't forget the trailing comma if there is only one progression)*:
```python
GRILLES_MYSTYLE = (
    (Chord1, Chord2, Chord3, Chord4),
    (Chord1, Chord3, Chord2, Chord4),
)
```

### Step 3: Add the Style to `STYLES = { ... }`
Copy the template below into the `STYLES` dictionary at the bottom of `styles_db.py`. Keep the display name to **13 characters max** so it fits cleanly on the 240×240 screen:

```python
"My New Style": {                   # Max 13 characters to fit cleanly on screen
    # --- Required Parameters ---
    "tempo": (0.18, 0.18),          # Eighth-note duration in sec (strong beat, off-beat).
                                    # Higher = slower. Equal = straight; strong > weak = swing.
    "basse": 33,                    # General MIDI patch (0-127) for Bass (Channel 1).
    "acc": 4,                       # General MIDI patch (0-127) for Chords (Channel 2).
    "solistes": (66, 11, 24),       # Tuple of GM patches (Channel 3) picked randomly for solos.
    "vol_solo": 95,                 # Soloist target volume (0 to 127).
    "grilles": GRILLES_JAZZ,        # Chord progression tuple defined in Step 2.
    "densite_solo": 0.45,           # Probability (0.0 to 1.0) of soloist playing passing notes.

    # --- Rhythm & Accompaniment ---
    # Drums (Channel 9): tuple of tracks (GM_Perc_Note, (Eighth_Notes_0_to_7), Strong_Vel, Weak_Vel)
    "batterie": (
        (42, (0, 1, 2, 3, 4, 5, 6, 7), 60, 40), # Closed Hi-Hat on all eighth notes
        (36, (0, 4), 85, 80),                   # Kick drum on beats 1 and 3
        (38, (2, 6), 90, 90)                    # Snare drum on beats 2 and 4
    ),
    # Bass pattern: semitone offset from Root_Bass_Note across the 8 eighth notes (None = rest)
    "basse_pat": (0, None, None, None, 7, None, None, None),
    # Accompaniment mode:
    #   "plaque"      : strums/plays full chord on eighth notes listed in "acc_croches"
    #   "alberti"     : arpeggiates note-by-note using "acc_motif" (default: (0, 2, 1, 2, 0, 3, 1, 3))
    #   "power_chord" : plays root + fifth + octave on "acc_croches" (supports "palm_mute": True)
    #   "riff_fuzz"   : alternates Power Chords on strong beats with a fast riff on off-beats
    #   "berlin_seq"  : 8-step synth bass sequence + sustained pad on eighth note 0
    #   "loop_5"      : asymmetric 5-step loop with quarter-tone pitch bends
    "acc_mode": "plaque",
    "acc_croches": (0, 3),

    # --- Optional Parameters ---
    "gamme": GAMME_SOLO,            # Scale used by the soloist (default: GAMME_SOLO)
    "perc_intro": 42,               # Percussion note for the 4-beat count-in (None = silent)
    "glissando": True,              # Adds a subtle pitch-bend scoop on solo note attacks
    "var_tempo": False,             # Organic tempo breathing (+/- 12%) on each progression
    "finale": "jazz",               # "jazz" (harmonic cadence) or "coupure_nette" (hard stop)
    "mode_solo": "standard",        # "standard", "baroque" (continuous trills), or "loop" (fixed riff)
    "crash_grille": False,          # Triggers a Crash cymbal (49) at the start of each progression
    "palm_mute": False,             # Mutes low string between chords (for "power_chord" mode)
    "break_final": ("solo_batterie", 0.25), # Final bar fill ("solo_batterie" or "larsen_fuzz")
    "progressif": (25, 55, 95),     # Time thresholds (in sec) to bring instruments in one by one
},
```

### General MIDI (GM) Instrument Cheat Sheet

| Track / Channel | Common GM Program / Note Numbers |
| :--- | :--- |
| **Bass (Channel 1)** | `32` Acoustic Bass, `33` Finger Bass, `34` Pick Bass, `36` Slap Bass, `38`/`39` Synth Bass |
| **Chords (Channel 2)** | `0` Piano, `4` Rhodes EP, `6` Harpsichord, `16`/`18` Organ, `24` Nylon Guitar, `25` Folk Guitar, `27` Clean Guitar, `29` Overdrive, `30` Distortion, `46` Harp, `89`/`90` Synth Pad |
| **Soloists (Channel 3)** | `11` Vibraphone, `21` Accordion, `22` Harmonica, `40` Violin, `48` Strings, `59` Muted Trumpet, `61` Brass, `62` Synth Brass, `65` Alto Sax, `66` Tenor Sax, `73` Flute, `80`/`81` Synth Lead |
| **Drums (Channel 9)** | `35`/`36` Kick, `37` Rimshot, `38`/`40` Snare, `39` Clap, `41` Low Tom, `42` Closed HH, `46` Open HH, `49`/`57` Crash, `51` Ride, `54` Tambourine, `70` Maracas, `81` Triangle |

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

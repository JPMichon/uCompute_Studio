# 📻 MidiJukeBox – MicroPython SD Card MIDI File Streamer

**MidiJukeBox** (`st7789_Midi_SD_Jukebox_V2.py`) is a standalone multi-track Standard MIDI File (`.mid`) player built for the **[uCompute-Studio](https://github.com)** expansion board and the **uCompute Ecosystem** (`uCompute` / `µCompute Junior`).

Instead of loading entire MIDI files into RAM, it streams track chunks directly from a **MicroSD card** with microsecond timing precision, sending real-time MIDI events (including Running Status, SysEx, and dynamic tempo changes) to external General MIDI or Roland MT-32 hardware synthesizers over **MIDI OUT**.

---

## ✨ Key Features

* **Direct-from-SD Multi-Track Streaming:** Parses Standard MIDI File (`MThd` / `MTrk`) headers and streams simultaneous tracks directly from `/sd` without RAM limits—capable of playing large, complex multi-track `.mid` arrangements.
* **Zero-Jitter Partial Screen Updates:** Uses a dedicated `memoryview` sub-buffer (`Y=120` to `Y=175`) to refresh live BPM readouts and the MIDI activity bar only during idle note intervals (`> 30 ms`), preventing SPI display writes from causing audio timing hiccups.
* **Full MIDI Protocol Support:** Handles Running Status, Note On/Off, Program Change, Control Change, Pitch Bend, SysEx (`0xF0`/`0xF7`), and real-time Meta Tempo (`0x51`) changes.
* **Hardware SD Activity Indicator:** Hooks into `sdcard.SDCard.readblocks` to blink the onboard system LED (`GP25` / `"LED"`) during physical 512-byte SD block reads.
* **Diagnostic Splash Screen:** Displays board architecture, MicroPython firmware version, available Flash storage, and free RAM at startup.
* **Universal Hardware Compatibility:** Supports both **µCompute Junior** (`IS_Junior = True`) and **uCompute / uCompute2** (`IS_Junior = False`), and can be replicated on a breadboard using a standard **Raspberry Pi Pico / Pico 2**.

---

## 🔧 Hardware Setup & Pinout

### Board Variant Toggle (`st7789_Midi_SD_Jukebox_V2.py`)
At the top of `st7789_Midi_SD_Jukebox_V2.py`, set `IS_Junior` to match your board:
```python
IS_Junior = True   # True for µCompute Junior, False for uCompute / uCompute2 (enables BL on GP06)
```

### Default GPIO Mapping

| Function | RP2040 / RP2350 GPIO | Target Module / Pin | Notes |
| :--- | :---: | :---: | :--- |
| **MIDI OUT (TX)** | **GP00** | **uCompute-Studio `H1` (GP00)** | 31,250 baud UART0 TX (`1024`-byte TX buffer) |
| **Display SCK** | **GP02** | ST7789 SPI0 SCK | 60 MHz SPI clock |
| **Display MOSI** | **GP03** | ST7789 SPI0 MOSI | Display data |
| **Display RESET** | **GP04** | ST7789 RES | Hardware reset |
| **Display DC** | **GP05** | ST7789 DC | Data / Command |
| **Display Backlight** | **GP06** | ST7789 BL | Used when `IS_Junior = False` |
| **MicroSD MISO** | **GP12** | MicroSD SPI1 MISO | Shared SPI1 bus |
| **MicroSD CS** | **GP13** | MicroSD SPI1 CS | Chip Select |
| **MicroSD SCK** | **GP14** | MicroSD SPI1 SCK | 10 MHz SPI1 clock |
| **MicroSD MOSI** | **GP15** | MicroSD SPI1 MOSI | Shared SPI1 bus |
| **System LED** | **GP25 / `LED`** | Onboard LED | Blinks on raw SD card block reads |
| **3-Button Ladder** | **GP26 (ADC0)** | Analog Resistor Buttons | `Up` (`< 7000`), `Select` (`< 12000`), `Down` (`< 16000`) |

---

## 🎮 Controls & Navigation

1. **Boot / System Info Screen:** Press **any button** to dismiss the hardware diagnostic screen and mount the SD card.
2. **Song Browser (`MIDI JUKEBOX`):** Lists all `.mid` files found in the root of your FAT32-formatted MicroSD card (`/sd`) in alphabetical order (6 visible rows at a time).

| Screen / State | Up Button | Select (Middle) Button | Down Button |
| :--- | :---: | :---: | :---: |
| **Boot Splash Screen** | Continue to Menu | Continue to Menu | Continue to Menu |
| **File Browser Menu** | Scroll Up (`Haut`) | Play Selected `.mid` (`Play`) | Scroll Down (`Bas`) |
| **Now Playing** | — | Stop Playback (`STOP`) | — |

*(Pressing **Select** during playback immediately stops the song, closes all open file handles, sends `All Notes Off` (`CC 123`) across all 16 MIDI channels, runs garbage collection, and returns to the file list.)*

---

## 🚀 Installation & Usage

1. Format a **MicroSD card** as **FAT32** and copy your Standard MIDI Files (`.mid`) into its **root directory**.
2. Flash **MicroPython** onto your board with `sdcard`, `st7789`, and `framebuf2` modules installed.
3. Insert the MicroSD card and attach **uCompute-Studio** to your **uCompute / µCompute Junior** (or wire `5V`, `GND`, `3V3`, and `GP00` to your standalone **Raspberry Pi Pico**).
4. Connect **uCompute-Studio `MIDI-OUT`** to a General MIDI sound module, Roland MT-32 (`mt32-pi`), hardware synthesizer, or DAW.
5. Upload `st7789_Midi_SD_Jukebox_V2.py` to your board and run it (or rename it to `main.py` for standalone boot).

---

## 📜 License

Part of the **[uCompute Ecosystem](https://github.com)**, released under the **Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0)** license.

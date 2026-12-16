# 🎹 midi bloom

> A local-first MIDI visualizer **and** an AI audio-to-MIDI converter — all in one page.
> Drop a `.mid` to watch falling notes glow on an 88-key piano, or drop an audio file and let a neural network transcribe it into MIDI. Runs entirely on your machine.

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

![midi bloom](docs/screenshot.jpg)

---

## ✨ Features

- **Synthesia-style visualizer** — 88-key piano with falling notes, glowing keys, particles and note names.
- **Play live** — plug in a MIDI controller (Web MIDI), or play with your laptop keyboard (two octaves, octave shift).
- **Practice / Learn mode** — the song pauses at every note/chord and waits until you play the right keys:
  - 🎚️ green outline = the keys to play, **green flash = correct**, **red flash = wrong**
  - 🔁 **Repeat** on a wrong note (rewinds and lets you retry the section)
  - ⏭️ **Skip** a hard note
  - 🎼 shows the current **and the next** note
- **AI audio → MIDI** — convert `mp3 / wav / flac / ogg` into an editable `.mid` using a state-of-the-art piano transcription model (notes + pedal).
- **GPU accelerated** — automatically uses an NVIDIA GPU (CUDA) when available (~2× faster than real-time); falls back to CPU.
- **Download the generated MIDI** from the Audio→MIDI panel.
- **Export video** — record the animation (with audio) to an MP4/WebM directly in the browser.
- **Themes that recolor the whole UI** (Dark, Sunset, Neon, Ocean, Mono) + volume slider + note-name toggle.
- **Bilingual UI** — English & فارسی (English by default), switchable in-app.
- **100% local & private** — no uploads, no accounts, no servers in the cloud.

---

## ✅ Requirements

- **Windows 10/11**
- **Python 3.12 – 3.14** (added to `PATH`, or installed with the `py` launcher)
- Internet connection **for the first run only** (downloads PyTorch + the model)
- *Optional:* an NVIDIA GPU for much faster audio→MIDI (CPU works too, but slower)

---

## 🚀 Quick start (Windows)

1. Download / clone this repo.
2. Double-click **`MidiBloom.bat`**.
   - On the **first run** it creates a Python environment and installs PyTorch (CUDA build) + the model (~2.5 GB, one time).
   - Then it starts a local server and opens **http://127.0.0.1:8756/** in your browser.
3. Keep the console window open while you use the app (closing it stops the server).

```bat
git clone https://github.com/<your-username>/MidiBloom.git
cd MidiBloom
MidiBloom.bat
```

---

## 🎛️ Usage

| Action | How |
|--------|-----|
| Visualize a MIDI | **Open MIDI** or drag a `.mid` onto the page |
| Audio → MIDI | **🎵 Audio→MIDI** → pick an audio file → **Convert** |
| Download the MIDI | after converting, click **💾 Download MIDI** in the Audio→MIDI panel |
| Export a video | **🎥 Export** (records the animation + audio) |
| Play live | MIDI controller, or your laptop keyboard (see shortcuts) |
| Practice mode | **🎯 Practice** — the song waits for the right keys. **🔁 Repeat** and **⏭️ Skip** appear only in this mode. |
| Toggle note names | **ABC** button |

### ⌨️ Keyboard shortcuts

| Key | Action |
|-----|--------|
| `Space` | Play / pause |
| `Z X C V B N M` · `S D G H J` | Lower octave (white · black) |
| `Q W E R T Y U` · `2 3 5 6 7` | Upper octave (white · black) |
| `←` / `→` | Octave down / up |
| `P` | Toggle **Repeat** (practice) |
| `Backspace` | **Skip** the current note (practice) |

---

## 🧠 How it works

```
Browser (midi_bloom.html)
  ├─ Canvas visualizer + Web Audio piano
  └─ POST /transcribe  ──►  Local Flask server (transcribe_server.py)
                              ├─ ffmpeg decode → 16 kHz mono
                              ├─ piano_transcription_inference (PyTorch CRNN)
                              │    → pitch + onset/offset + velocity + sustain
                              └─ returns a .mid file
```

- **Visualizer:** vanilla JS + `<canvas>`; MIDI is parsed client-side.
- **Transcription:** [piano_transcription_inference](https://github.com/qiuqiangkong/piano_transcription_inference)
  by Qiuqiang Kong (high-resolution piano transcription with pedals).
- **Server:** Flask (local only, `127.0.0.1`).
- **GPU:** PyTorch CUDA build (`cu128`) is used automatically when a CUDA device is present.

---

## ⚠️ Accuracy note

Automatic music transcription is **not perfect**. Clean, solo piano recordings transcribe very well; heavy reverb, noise, or multiple instruments will introduce errors. Expect to do minor cleanup for a flawless result. Multi-instrument audio should be source-separated first.

---

## 🗂️ Project structure

```
MidiBloom.bat         # launcher (double-click)
midi_bloom.html       # the web app (visualizer + audio→MIDI UI + export)
transcribe_server.py  # local Flask server + transcription model
requirements.txt      # Python dependencies
LICENSE               # MIT
```

---

## 📄 License

[MIT](LICENSE) — free and open source. The transcription model
(`piano_transcription_inference`) is distributed by its authors under its own license.

---

## 🇮🇷 راهنمای سریع (فارسی)

1. این مخزن را دانلود یا کلون کن.
2. روی **`MidiBloom.bat`** دوبار کلیک کن.
   - بار اول خودش محیط پایتون و PyTorch (نسخهی CUDA) را نصب میکند (~۲.۵GB، فقط یکبار، نیاز به اینترنت).
   - بعد سرور محلی را بالا میآورد و مرورگر را روی `http://127.0.0.1:8756/` باز میکند.
3. پنجرهی کنسول را باز نگه دار.
4. داخل صفحه:
   - فایل `.mid` را رها کن تا ویژوال پخش شه.
   - یا با **🎵 صدا→MIDI** صدا را تبدیل کن و با **💾 Download MIDI** دانلود کن.
   - **نوازندگی زنده:** کنترلر MIDI یا کیبورد لپ‌تاپ (`Z X C V…` / `S D G H J`)، تعویض اکتاو با `←`/`→`.
   - **حالت تمرین:** دکمه‌ی **🎯 Practice**؛ **🔁 Repeat** روی نُت اشتباه بخش را تکرار می‌کند، **⏭️ Skip** نُت سخت را رد می‌کند (کلید `Backspace`). این دو دکمه فقط در حالت تمرین دیده می‌شوند.

**پیشنیازها:** ویندوز، Python 3.12–3.14، اینترنت فقط برای بار اول. GPU NVIDIA اختیاری (خیلی سریعتر).

---

<p align="center">ساخته‌شده با ❤️ برای نوازنده‌ها</p>

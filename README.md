# 🎹 midi bloom

🌍 **Language / زبان:** [English](#en) · [فارسی](#fa)

> A local-first **MIDI visualizer** *and* an **AI audio-to-MIDI** converter — all in one page.
> Drop a `.mid` to watch falling notes glow on an 88-key piano, or drop an audio file and let a neural network transcribe it into MIDI.
> **Play along with a MIDI controller** (Web MIDI) or your laptop keyboard — everything runs on your own machine.

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
![MIDI input](https://img.shields.io/badge/MIDI%20controller-supported-6cf)
![MIDI input](https://img.shields.io/badge/laptop%20keyboard-supported-6cf)
![Cross-platform](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-brightgreen)

![midi bloom — piano visualizer demo](docs/demo.gif)

---

<a id="en"></a>
## ✨ Features

- **Synthesia-style visualizer** — 88-key piano with falling notes, glowing keys, particles and note names.
- **🎹 MIDI controller support** — connect **any** MIDI keyboard/controller (Web MIDI): play it live in the app, and use it in Practice mode. Also playable with your laptop keyboard or by **clicking / tapping the on-screen keys** (two octaves, octave shift).
- **Practice / Learn mode** — the song pauses at every note/chord and waits until you play the right keys:
  - 🎚️ green outline = keys to play · **green flash = correct** · **red flash = wrong**
  - 🔁 **Repeat** on a wrong note (rewinds so you can retry the section)
  - ⏭️ **Skip** a hard note
  - 🎼 shows the current **and the next** note
- **AI audio → MIDI** — convert `mp3 / wav / flac / ogg` into an editable `.mid` using a state-of-the-art piano transcription model (notes + pedal).
- **GPU accelerated** — automatically uses an NVIDIA GPU (CUDA) when available (~2× faster than real-time); falls back to CPU.
- **Download the generated MIDI** from the Audio→MIDI panel.
- **Export video** — record the animation (with audio) to an MP4/WebM directly in the browser.
- **Themes that recolor the whole UI** (Dark, Sunset, Neon, Ocean, Mono) + volume slider + note-name toggle.
- **Bilingual UI** — English & فارسی (English by default), switchable in-app.
- **🌍 Cross-platform** — the app is a web page, so it runs on **Windows, macOS and Linux** in any modern browser. The one-click launcher is for Windows; on macOS/Linux start it with `python transcribe_server.py`.
- **100% local & private** — no uploads, no accounts, no cloud servers.

## ✅ Requirements

- **OS:** any — **Windows, macOS or Linux** (the app runs in the browser; the one-click `MidiBloom.bat` is for Windows, on macOS/Linux run `python transcribe_server.py`)
- **Python 3.12 – 3.14** (for the audio→MIDI server; added to `PATH`, or via the `py` launcher)
- Internet **for the first run only** (downloads PyTorch + the model)
- *Optional:* an NVIDIA GPU (much faster audio→MIDI)
- *Optional:* any **MIDI controller** (USB MIDI) for live play & practice

## 🚀 Quick start (Windows)

1. Download / clone this repo.
2. Double-click **`MidiBloom.bat`**.
   - On the **first run** it creates a Python environment and installs PyTorch (CUDA build) + the model (~2.5 GB, one time).
   - Then it starts a local server and opens **http://127.0.0.1:8756/** in your browser.
3. Keep the console window open while you use the app.

```bat
git clone https://github.com/soroodi/MidiBloom.git
cd MidiBloom
MidiBloom.bat
```

## 🎛️ Usage

| Action | How |
|--------|-----|
| Visualize a MIDI | **Open MIDI** or drag a `.mid` onto the page |
| Audio → MIDI | **🎵 Audio→MIDI** → pick an audio file → **Convert** |
| Download the MIDI | after converting, click **💾 Download MIDI** in the Audio→MIDI panel |
| **Play with a MIDI controller** | plug in any MIDI keyboard/controller and play |
| Play live (laptop) | your keyboard (see shortcuts below) |
| Play a single note | **click / drag** across the on-screen piano keys |
| Practice mode | **🎯 Practice** — the song waits for the right keys. **🔁 Repeat** and **⏭️ Skip** appear only in this mode. |
| Export a video | **🎥 Export** (records the animation + audio) |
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

## 🧠 How it works

```
Browser (midi_bloom.html)
  ├─ Canvas visualizer + Web Audio piano
  ├─ Web MIDI  → live input (MIDI controller) + Practice mode
  └─ POST /transcribe  ──►  Local Flask server (transcribe_server.py)
                              ├─ ffmpeg decode → 16 kHz mono
                              ├─ piano_transcription_inference (PyTorch CRNN)
                              │    → pitch + onset/offset + velocity + sustain
                              └─ returns a .mid file
```

- **Visualizer:** vanilla JS + `<canvas>`; MIDI is parsed client-side.
- **Piano sound:** a sampled grand piano is streamed on first use; until it finishes loading the app stays **silent** and shows a **“Loading piano…”** message (no synthetic fallback).
- **Live input:** [Web MIDI API](https://developer.mozilla.org/docs/Web/API/Web_MIDI_API) (MIDI controllers) + a QWERTY keyboard fallback.
- **Transcription:** [piano_transcription_inference](https://github.com/qiuqiangkong/piano_transcription_inference) by Qiuqiang Kong (high-resolution piano transcription with pedals).
- **Server:** Flask (local only, `127.0.0.1`).
- **GPU:** PyTorch CUDA build (`cu128`) is used automatically when a CUDA device is present.

## ⚠️ Accuracy note

Automatic music transcription is **not perfect**. Clean, solo piano recordings transcribe very well; heavy reverb, noise, or multiple instruments will introduce errors. Expect to do minor cleanup for a flawless result. Multi-instrument audio should be source-separated first.

## 🗂️ Project structure

```
MidiBloom.bat         # launcher (double-click)
midi_bloom.html       # the web app (visualizer + live input + practice + audio→MIDI UI + export)
transcribe_server.py  # local Flask server + transcription model
requirements.txt      # Python dependencies
LICENSE               # MIT
```

## 📄 License

[MIT](LICENSE) — free and open source. The transcription model (`piano_transcription_inference`) is distributed by its authors under its own license.

---

<a id="fa"></a>
## 🇮🇷 فارسی

🌍 **زبان:** [English](#en) · [فارسی](#fa)

> **ویژوالایزر MIDI** به‌همراه **تبدیل صدا به MIDI با هوش مصنوعی** — همه در یک صفحه.
> یک فایل `.mid` بده تا نُت‌های ریزشونده روی پیانوی ۸۸ کلید بدرخشن، یا یک فایل صوتی بده تا شبکه‌ی عصبی آن را به MIDI تبدیل کند.
> **با یک MIDI controller یا کیبورد لپ‌تاپ همراه‌اش بنواز** — همه‌چیز کاملاً روی سیستم خودت اجرا می‌شود.

### ✨ امکانات

- **ویژوالایزر سبک Synthesia** — پیانوی ۸۸ کلید با نُت‌های ریزشونده، کلیدهای نورانی، ذرات و نام نُت‌ها.
- **🎹 پشتیبانی از MIDI controller** — **هر** کیبورد یا کنترلر MIDI را وصل کن (Web MIDI) و زنده بنواز؛ در حالت تمرین هم استفاده می‌شود. با کیبورد لپ‌تاپ یا **کلیک روی کلیدهای روی صفحه** هم می‌توانی بنوازی (دو اکتاو + تعویض اکتاو).
- **حالت تمرین / Learn** — آهنگ در هر نُت/آکورد می‌ایستد و منتظر می‌ماند تا کلیدهای درست را بزنی:
  - 🎚️ قاب سبز = کلیدهایی که باید بزنی · **فلش سبز = درست** · **فلش سرخ = اشتباه**
  - 🔁 **Repeat** روی نُت اشتباه (همان بخش تکرار می‌شود)
  - ⏭️ **Skip** برای رد کردن یک نُت سخت
  - 🎼 نمایش نُتِ فعلی **و نُتِ بعدی**
- **تبدیل صدا → MIDI** — تبدیل `mp3 / wav / flac / ogg` به فایل `.mid` با یک مدل ترنسکریپشنِ پیانو (نُت + پدال).
- **شتاب GPU** — در صورت وجود کارت NVIDIA (CUDA) خودکار استفاده می‌شود (~۲ برابر سریع‌تر از زمان واقعی)؛ در غیر این صورت CPU.
- **دانلود MIDI** — از داخل پنل «صدا→MIDI».
- **خروجی ویدیو** — ضبط انیمیشن (همراه صدا) به MP4/WebM در همان مرورگر.
- **تم‌ها که کل رابط را رنگی می‌کنند** (Dark، Sunset، Neon، Ocean، Mono) + اسلایدر صدا + نمایش/مخفی نام نُت‌ها.
- **رابط دوزبانه** — انگلیسی و فارسی (پیش‌فرض انگلیسی)، قابل تعویض داخل برنامه.
- **🌍 کراس‌پلتفرم** — برنامه یک صفحه‌ی وب است، پس روی **ویندوز، مک و لینوکس** در هر مرورگر مدرن اجرا می‌شود. لانچرِ یک‌کلیکی برای ویندوز است؛ در مک/لینوکس با `python transcribe_server.py` اجرا کن.
- **۱۰۰٪ محلی و خصوصی** — بدون آپلود، بدون اکانت، بدون سرور ابری.

### ✅ پیش‌نیازها

- **سیستم‌عامل:** هر چیزی — **ویندوز، مک یا لینوکس** (برنامه در مرورگر اجرا می‌شود؛ لانچرِ یک‌کلیکی `MidiBloom.bat` برای ویندوز است و در مک/لینوکس با `python transcribe_server.py` اجرا کن)
- **Python 3.12 تا 3.14** (برای سرورِ صدا→MIDI؛ در `PATH` یا از طریق `py`)
- اینترنت **فقط برای بار اول** (دانلود PyTorch + مدل)
- *اختیاری:* کارت گرافیک NVIDIA (برای تبدیل سریع‌تر)
- *اختیاری:* یک **MIDI controller** (USB MIDI) برای نوازندگی زنده و تمرین

### 🚀 شروع سریع

1. این مخزن را دانلود یا کلون کن.
2. روی **`MidiBloom.bat`** دوبار کلیک کن.
   - بار اول خودش محیط پایتون و PyTorch (نسخه CUDA) و مدل را نصب می‌کند (~۲.۵GB، فقط یک‌بار).
   - سپس سرور محلی را بالا می‌آورد و مرورگر را روی `http://127.0.0.1:8756/` باز می‌کند.
3. پنجره‌ی کنسول را باز نگه دار.

### 🎛️ استفاده

| کار | چطور |
|-----|------|
| نمایش یک MIDI | **Open MIDI** یا رها کردن فایل `.mid` روی صفحه |
| صدا → MIDI | **🎵 صدا→MIDI** → انتخاب فایل → **Convert** |
| دانلود MIDI | بعد از تبدیل، دکمه‌ی **💾 Download MIDI** در پنل |
| **نوازندگی با MIDI controller** | هر کیبورد/کنترلر MIDI را وصل کن و بنواز |
| پخش یک نُت | روی کلیدهای پیانو **کلیک** کن (یا بکش) |
| نوازندگی با کیبورد لپ‌تاپ | با کلیدها (جدول پایین) |
| حالت تمرین | **🎯 Practice** — آهنگ منتظر نُتِ درست می‌ماند. **🔁 Repeat** و **⏭️ Skip** فقط در این حالت دیده می‌شوند. |
| خروجی ویدیو | **🎥 Export** |
| نام نُت‌ها | دکمه‌ی **ABC** |

### ⌨️ شورتکات‌های کیبورد

| کلید | کار |
|------|-----|
| `Space` | پخش / توقف |
| `Z X C V B N M` · `S D G H J` | اکتاو پایین (سفید · سیاه) |
| `Q W E R T Y U` · `2 3 5 6 7` | اکتاو بالا (سفید · سیاه) |
| `←` / `→` | اکتاو پایین / بالا |
| `P` | روشن/خاموش **Repeat** (تمرین) |
| `Backspace` | **Skip** نُتِ فعلی (تمرین) |

### 🧠 چطور کار می‌کند

```
مرورگر (midi_bloom.html)
  ├─ ویژوالایزر Canvas + پیانوی Web Audio
  ├─ Web MIDI  → ورودی زنده (MIDI controller) + حالت تمرین
  └─ POST /transcribe  ──►  سرور محلی Flask (transcribe_server.py)
                              ├─ ffmpeg: تبدیل به 16kHz mono
                              ├─ piano_transcription_inference (CRNN با PyTorch)
                              └─ خروجی فایل .mid
```

- **صدای پیانو:** یک پیانوی سمپل‌شده بار اول دریافت می‌شود؛ تا آماده‌شدن، برنامه **ساکت** است و پیغام **«در حال بارگذاری پیانو…»** نمایش داده می‌شود (بدون صدای سینت).

### ⚠️ نکته‌ی دقت

ترنسکریپشن خودکار **بی‌نقص نیست**. پیانوی سولو و تمیز خیلی خوب تبدیل می‌شود؛ ولی ریورب زیاد، نویز یا چند ساز خطا ایجاد می‌کند. برای نتیجه‌ی بی‌نقص معمولاً یک ویرایش کوچک لازم است.

### 📄 لایسنس

[MIT](LICENSE) — رایگان و اوپن‌سورس.

---

<p align="center">Made with ❤️ for pianists · ساخته‌شده با ❤️ برای نوازندگان</p>

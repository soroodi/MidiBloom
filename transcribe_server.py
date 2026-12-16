"""
transcribe_server.py — سرور لوکالِ تبدیل صدا به MIDI (پایه‌ی صفحه‌ی midi_bloom)

- صفحه‌ی midi_bloom.html را روی http://127.0.0.1:8756/ سرو می‌کند.
- مسیر POST /transcribe فایل صوتی می‌گیرد و MIDI برمی‌گرداند (مدل piano_transcription_inference).

اجرا:
    .venv\\Scripts\\python.exe transcribe_server.py
سپس در مرورگر:  http://127.0.0.1:8756/
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import traceback

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

from flask import Flask, request, send_from_directory, Response, jsonify

BASE = os.path.dirname(os.path.abspath(__file__))
PORT = int(os.environ.get("A2M_PORT", "8756"))

CKPT = os.path.join(os.path.expanduser("~"), "piano_transcription_inference_data",
                    "note_F1=0.9677_pedal_F1=0.9186.pth")
CKPT_URL = ("https://zenodo.org/record/4034264/files/"
            "CRNN_note_F1%3D0.9677_pedal_F1%3D0.9186.pth?download=1")
CKPT_MIN = 160_000_000

# --- progress tracking (parsed from the model's "Segment i / N" output) ---
PROG = {"active": False, "cur": 0, "total": 0, "started": 0.0, "done": False,
        "error": None, "aud_sec": 0.0, "est": None}
_SEG = re.compile(r"Segment\s+(\d+)\s*/\s*(\d+)")


class _Tee:
    def __init__(self, real):
        self.real = real
        self.buf = ""

    def write(self, s):
        self.real.write(s)
        self.buf += s
        while "\n" in self.buf:
            line, self.buf = self.buf.split("\n", 1)
            m = _SEG.search(line)
            if m:
                PROG["cur"] = int(m.group(1))
                PROG["total"] = int(m.group(2))

    def flush(self):
        try:
            self.real.flush()
        except Exception:
            pass

app = Flask(__name__, static_folder=None)

_model = None
DEVICE = None
_model_lock = threading.Lock()
_run_lock = threading.Lock()


@app.after_request
def _cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Methods"] = "GET,POST,OPTIONS"
    resp.headers["Access-Control-Allow-Headers"] = "*"
    resp.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    return resp


def _ffmpeg():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return shutil.which("ffmpeg")


def to_wav(src, dst, sr=16000):
    ff = _ffmpeg()
    if not ff:
        raise RuntimeError("ffmpeg پیدا نشد (pip install imageio-ffmpeg)")
    p = subprocess.run([ff, "-y", "-i", src, "-ac", "1", "-ar", str(sr),
                        "-f", "wav", dst], capture_output=True)
    if p.returncode != 0:
        raise RuntimeError("decode failed: " + p.stderr.decode("utf-8", "ignore")[-500:])


def ensure_ckpt():
    if os.path.exists(CKPT) and os.path.getsize(CKPT) > CKPT_MIN:
        return CKPT
    os.makedirs(os.path.dirname(CKPT), exist_ok=True)
    try:
        import requests
    except Exception:
        return None
    for _ in range(40):
        have = os.path.getsize(CKPT) if os.path.exists(CKPT) else 0
        if have > CKPT_MIN:
            return CKPT
        headers = {"Range": f"bytes={have}-"} if have else {}
        try:
            with requests.get(CKPT_URL, headers=headers, stream=True,
                              timeout=120, allow_redirects=True) as r:
                if r.status_code == 416:
                    break
                r.raise_for_status()
                mode = "ab" if (have and r.status_code == 206) else "wb"
                with open(CKPT, mode) as f:
                    for c in r.iter_content(1 << 20):
                        if c:
                            f.write(c)
        except Exception:
            time.sleep(2)
    return CKPT if os.path.getsize(CKPT) > CKPT_MIN else None


def get_model():
    global _model, DEVICE
    if _model is None:
        with _model_lock:
            if _model is None:
                import torch
                from piano_transcription_inference import PianoTranscription
                try:
                    torch.set_num_threads(max(1, (os.cpu_count() or 4)))
                    torch.set_num_interop_threads(1)
                except Exception:
                    pass
                dev = "cuda" if torch.cuda.is_available() else "cpu"
                DEVICE = dev
                ckpt = ensure_ckpt()
                print(f"[model] loading on {dev} (ckpt={ckpt}) …", flush=True)
                _model = PianoTranscription(device=dev, checkpoint_path=ckpt)
                print("[model] ready", flush=True)
    return _model


def load_audio_safe(path):
    # با librosa مستقیم می‌خوانیم (load_audioِ پکیج روی ویندوز بک‌اند audioread ندارد)
    import librosa
    y, _ = librosa.load(path, sr=16000, mono=True)
    return y


@app.route("/")
def index():
    return send_from_directory(BASE, "midi_bloom.html")


@app.route("/health")
def health():
    return jsonify(ok=True, model_loaded=_model is not None, device=DEVICE)


@app.route("/progress")
def progress():
    p = dict(PROG)
    total = p["total"] or 0
    if total:
        frac = p["cur"] / total
    else:
        frac = 0.05 if p["active"] else (1.0 if p["done"] else 0.0)
    eta = None
    if p["active"] and total and p["cur"] > 0:
        elapsed = time.time() - p["started"]
        eta = max(0.0, elapsed / p["cur"] * (total - p["cur"]))
    return jsonify(active=p["active"], done=p["done"], cur=p["cur"], total=total,
                   frac=frac, eta=eta, error=p["error"],
                   aud_sec=p["aud_sec"], est=p["est"])


@app.route("/transcribe", methods=["POST", "OPTIONS"])
def transcribe():
    if request.method == "OPTIONS":
        return ("", 204)
    f = request.files.get("audio")
    if not f:
        return jsonify(error="فایل صوتی دریافت نشد"), 400

    ext = os.path.splitext(f.filename or "")[1] or ".wav"
    fd, inpath = tempfile.mkstemp(suffix=ext, prefix="a2m_")
    os.close(fd)
    f.save(inpath)
    wav = inpath + ".wav"
    mid = inpath + ".mid"
    try:
        to_wav(inpath, wav)
        PROG.update(active=True, cur=0, total=0, started=time.time(), done=False,
                    error=None, aud_sec=0.0, est=None)
        with _run_lock:
            audio = load_audio_safe(wav)
            PROG["aud_sec"] = len(audio) / 16000.0
            factor = 0.5 if DEVICE == "cuda" else 4.3
            PROG["est"] = factor * PROG["aud_sec"] + 6
            model = get_model()
            old = sys.stdout
            sys.stdout = _Tee(old)
            try:
                model.transcribe(audio, mid)
            finally:
                sys.stdout = old
        with open(mid, "rb") as fh:
            data = fh.read()
        PROG.update(active=False, done=True, cur=PROG["total"] or PROG["cur"])
        return Response(data, mimetype="audio/midi",
                        headers={"Content-Disposition": 'attachment; filename="transcribed.mid"'})
    except Exception as e:
        PROG.update(active=False, done=True, error=str(e))
        return jsonify(error=str(e), trace=traceback.format_exc()[-1500:]), 500
    finally:
        for p in (inpath, wav, mid):
            try:
                os.remove(p)
            except Exception:
                pass


def _detect_device():
    global DEVICE
    try:
        import torch
        DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
    except Exception:
        DEVICE = "cpu"


if __name__ == "__main__":
    _detect_device()
    url = f"http://127.0.0.1:{PORT}/"
    print("\n  midi bloom - audio to MIDI server")
    print(f"  ->  {url}  (device: {DEVICE})\n", flush=True)
    try:
        import webbrowser
        threading.Timer(1.5, lambda: webbrowser.open(url)).start()
    except Exception:
        pass
    app.run(host="127.0.0.1", port=PORT, threaded=True)
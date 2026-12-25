import os, shutil, sys, threading, time
sys.path[:0] = ["backend", "."]
from pathlib import Path
import psutil
engine = "voxcpm2"; data = Path(os.environ["OMNIVOICE_DATA_DIR"])
if __name__ == "__main__":
    from services import sidecar_install as si
    r = si.start_install(engine)
    while r["status"] == "started" and si._jobs[engine]["state"] == "running": time.sleep(1)
    print("PROOF install", si._jobs[engine]["state"], flush=True)
    from services.tts_backend import get_backend_class
    voice = data / "sample.wav"; shutil.copy("backend/assets/samples/demo_voice.wav", voice)
    low = [1e9, 1e9]
    def watch():
        while True:
            m, s = psutil.virtual_memory(), psutil.swap_memory(); low[0] = min(low[0], m.available / 2**30); low[1] = min(low[1], s.free / 2**30); time.sleep(.5)
    threading.Thread(target=watch, daemon=True).start()
    m = psutil.virtual_memory(); print(f"PROOF memory {m.total/2**30:.1f} GB, swap {psutil.swap_memory().total/2**30:.1f} GB", flush=True)
    bad = 0
    for i in range(4):
        b = get_backend_class(engine)(); t = time.time(); low[:] = [1e9, 1e9]
        try: wav = b.generate("Hello there.", language="en", ref_audio=str(voice), ref_text=None); r = f"ok {wav.shape[-1]/b.sample_rate:.1f}s"
        except Exception as e: bad += 1; r = "FAILED " + ascii(e)[:260]
        print(f"PROOF load {i+1} in {time.time()-t:.0f}s, least free memory {low[0]:.1f} GB, swap {low[1]:.1f} GB: {r}", flush=True)
        b.shutdown()
    print("PROOF crashes", bad, flush=True); sys.exit(bool(bad))

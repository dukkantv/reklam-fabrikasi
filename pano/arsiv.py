"""1855 haritasının İstanbul bölümünü büyük çözünürlükte keser."""
import io, os, subprocess, sys, time, urllib.request, urllib.error
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "pillow"], check=True)
import importlib, site; importlib.invalidate_caches(); site.main(); sys.path.append(site.getusersitepackages())
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
UA = "GizliTarihPano/1.0 (https://github.com/dukkantv/reklam-fabrikasi; dukkan.tvstudio@gmail.com)"
for i in range(5):
    try:
        b = urllib.request.urlopen(urllib.request.Request("https://upload.wikimedia.org/wikipedia/commons/3/33/1855_map_the_Aegean_Sea_and_Istanbul.jpg", headers={"User-Agent": UA}), timeout=180).read(); break
    except urllib.error.HTTPError as e: print(e.code); time.sleep(20)
im = Image.open(io.BytesIO(b)).convert("RGB"); w, h = im.size; print(w, h)
im = im.crop((int(.1 * w), int(.6 * h), int(.95 * w), int(.95 * h)))
im = im.crop((int(.035 * im.width), int(.05 * im.height), int(.915 * im.width), int(.92 * im.height))); im.thumbnail((4200, 4200), Image.LANCZOS)
os.makedirs("pano/aday2", exist_ok=True); im.save("pano/aday2/harita.jpg", quality=90); print(im.size)

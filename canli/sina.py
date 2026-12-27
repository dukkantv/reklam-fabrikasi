import os, subprocess, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sunucu_yayin as S
def dene(ad, key, adres, L):
    print("==", ad, flush=True); Y = S.Yayin(L); d = {}
    def ko():
        try: Y.calistir(key, adres, rapor=5); d["ok"] = 1
        except Exception as e: d["h"] = repr(e)
    t = threading.Thread(target=ko, daemon=True); b = time.time(); t.start(); t.join(45)
    if t.is_alive():
        print("TAKILDI", round(time.time() - b)); r = subprocess.run("ps -eo pid,ppid,stat,wchan:20,pcpu,args | grep '[f]fmpeg' | cut -c1-230; for p in $(pgrep ffmpeg); do echo PID $p; ls -l /proc/$p/fd 2>/dev/null | awk '{print $9,$10,$11}' | tr '\\n' ';'; for x in /proc/$p/task/*; do cat $x/comm $x/wchan 2>/dev/null | tr '\\n' ' '; done; echo; done", shell=True, capture_output=True, text=True); print(r.stdout[-6000:], flush=True); import faulthandler; faulthandler.dump_traceback(all_threads=True); subprocess.run("pkill -9 ffmpeg", shell=True); Y.dur.set(); time.sleep(3)
    print("sonuç", d, flush=True)
P = [("bekleme", "/tmp/b.mp4", 25.), ("marmara", "/tmp/b.mp4", 25.)]
dene("dosya", None, "/tmp/o.mp4", P)
subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-listen", "1", "-i", "rtmp://127.0.0.1:1935/live2/abc", "-c", "copy", "/tmp/al.flv"]); time.sleep(1); dene("rtmp", "abc", "rtmp://127.0.0.1:1935/live2/", P); os._exit(0)

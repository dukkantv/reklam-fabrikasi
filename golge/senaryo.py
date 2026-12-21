# Vaka → Gölge sahneleri. Vakada elle yazılmış "golge": {"satirlar": [...]} varsa o kullanılır (en iyi sonuç); yoksa vaka metninden kendiliğinden kurulur.
import os, re, sys
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from motor import buyuk, sade
import kapak_seo

def cumle(m): return [c.strip() for c in re.split(r"(?<=[.!?…])\s+(?=[A-ZÇĞİÖŞÜ0-9])", m.strip()) if c.strip()]
def _nes(metin, n=1, yedek=None):
    if re.search(r"\bfiş(i|in|ler)", metin): return [["receipt"]]
    r = [x for x in kapak_seo.nesne_bul([(metin, 1)], "kasakurgu") if x not in ("detective", "man", "woman", "skull", "coffin")][:n]; return [[x] for x in r] or ([[yedek]] if yedek else [])
def _soz(m, en=34):
    c = re.split(r"(?<=[.,!?])\s", m)[0].rstrip(".,"); w = c.split(); o = ""
    for x in w:
        if len(o) + len(x) > en: return o.rstrip(",") + "…"
        o = (o + " " + x).strip()
    return o + "."
def _saat(m): r = re.search(r"\b(\d{1,2}:\d{2})", m); return f"SAAT {r[1]}" if r else None
def bul(v):
    """çalınan/kritik nesne"""
    if v.get("nesne"): return v["nesne"]
    r = _nes(v["baslik"] + " " + v["olay"], 1, "locked"); return r[0][0]

def otomatik(v, uzun=False, no=None):
    S = []; ad = [x["ad"] for x in v["supheliler"]]; sk = {"katil": "Katil", "hirsiz": "Hırsız"}.get(v.get("tur"), "Suçlu"); d = v["dogru"]; ana = bul(v)
    if uzun: S.append(dict(s="kart", m=f"Vaka {no}. | *{' *'.join(v['baslik'].split())}.", no=no, zor=buyuk(v.get("zorluk", "")), nesne=[[ana]], yazi=[[buyuk(v["baslik"]), "", "s"]]))
    else: S.append(dict(s="kanca", m=f"{v['baslik']}. | Üç şüpheli var. | Ve biri *yalan söylüyor.", vur="biri", nesne=[[ana]], yazi=[["3 ŞÜPHELİ", "üç"], ["1 YALANCI", "biri", "k"]]))
    for j, c in enumerate(cumle(v["olay"]) + (cumle(v.get("detay", "")) if uzun else [])):
        cal = re.search(r"(çalın\w*|kayb\w+|kayıp\w*|kopyalan\w*)", c); e = dict(s="yer", m=c, nesne=_nes(c)); st = _saat(c)
        if cal and not any("cal" in x for x in S): e.update(cal=cal[1], nesne=[[ana if v.get("nesne") else (_nes(c) or [[ana]])[0][0], "", "s"]], yazi=[[st or "O GECE", ""], ["ÇALINDI!" if "çal" in cal[1] else "KAYIP!", cal[1], "k"]])
        elif st: e["yazi"] = [[st, ""]]
        S.append(e)
    for i, m in enumerate(v.get("ifadeler", [])[:3]): S.append(dict(s="ifade", i=i, m=f"*{ad[i]}. | {m}", rol=v["supheliler"][i].get("rol", ""), soz=(v.get("sozler") or [_soz(x) for x in v["ifadeler"]])[i], nesne=_nes(m)))
    for i, m in enumerate(v["ipuclari"][:3]): S.append(dict(s="ipucu", no=i + 1, m=m, nesne=_nes(m, 1, "memo"), yazi=[["İYİ BAK", ""]]))
    S.append(dict(s="soru", m=("Videoyu *durdur | ve düşün. " if uzun else "Şimdi *dikkatli *düşün. ") + f"| *{sk} *kim?", yazi=[["ÜÇ İFADE, BİR YALAN" if v.get("ifadeler") else "HANGİSİ?", ""]], say=10 if uzun else 5))
    C = cumle(v["cozum"]); son = [c for c in C if re.search(r"(alan|katil|kopyalayan|yapan|suçlu|hırsız)\b.*" + re.escape(ad[d]), c, re.I)]; ac = [c for c in C if c not in son]
    S += [dict(s="acikla", m=c, nesne=[[(_nes(c) or [[ana]])[0][0], "", "s"]], yazi=[["ÇÜNKÜ…" if j == 0 else "YANİ…", ""]]) for j, c in enumerate(ac)]
    S.append(dict(s="suclu", m=f"{sk}, | *{ad[d]}!", vur=1))
    if uzun:
        for i, m in enumerate(v.get("analiz", [])[:3]): S.append(dict(s="masum", i=i, m=m, nesne=[]))
    else: S.append(dict(s="kapanis", m="Dosya *kapandı. | Sen *kaç *saniyede buldun?", vur="kapandı", yazi=[["KAÇ SANİYEDE BULDUN?", "kaç", "s"]]))
    return S

def satirlar(v):
    g = v.get("golge") or {}; S = [dict(x) for x in g.get("satirlar", [])] or otomatik(v)
    if any(x["s"] == "ifade" and "rol" not in x for x in S):
        for x in S:
            if x["s"] == "ifade": x.setdefault("rol", v["supheliler"][x["i"]].get("rol", ""))
    return S

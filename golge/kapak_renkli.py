"""Dedektif Gölge kapakları: renkli, spot ışıklı eski Kasa Kurgu sahnesi (kapak_ciz.s_kasa).
29 Ara 2026, Levent: "kapak fotoğrafları daha önce güzeldi, bir önceki kapak sistemine dön". Videonun tarzı değişmez, yalnız kapak.
Hata olursa çağıran taraf siyah-beyaz Gölge kapağına düşer; video yine çıkar."""
import os, sys
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if KOK not in sys.path: sys.path.append(KOK)
import senaryo


def nesneler(v, S0=None):
    """önce elle seçilen nesne, sonra kapaktaki yazıda geçen, sonra açılış sahnesindeki, en son vakanın metninde geçen"""
    import kapak_seo
    g = v.get("golge") or {}; K = g.get("kapak") or [v["baslik"]]; bul = lambda m: kapak_seo.nesne_bul(m, "kasakurgu")
    L = [g.get("kapak_nesne"), v.get("nesne")] + bul([(K[0].split()[-1], 5), (K[0], 3), (v["baslik"], 2)])
    try: L.append(S0["nesne"][0][0])
    except (TypeError, KeyError, IndexError): pass
    L += bul([(v["olay"], 1)]) + [senaryo.bul(v)]; o = []
    for x in L:
        if x and x not in o and x not in ("man", "woman", "boy", "girl", "baby", "performing-arts") and os.path.exists(os.path.join(KOK, "simgeler", x + ".webp")): o.append(x)
    if "otopark" in kapak_seo.alt(K[0] + v["baslik"]): o = ["automobile"] + [x for x in o if x not in ("electric-plug", "automobile")]      # park fişi priz değildir
    if len(o) > 1: o = [x for x in o if x not in ("locked", "unlocked")] or o      # asma kilit senaryonun "nesne yok" yedeği
    return o[:2] or ["magnifying-glass-tilted-left"]


def kisa(v, S0, no, yol):
    import kapak_ciz
    K = (v.get("golge") or {}).get("kapak") or [v["baslik"], "KİM YALAN SÖYLÜYOR?"]
    kapak_ciz.ciz("kasakurgu", {"konu": kapak_ciz.ust(K[0]).replace("Wİ-Fİ", "WI-FI"), "kanca": kapak_ciz.ust(K[1]), "nesneler": nesneler(v, S0), "zemin": no % 6}, yol)


def uzun(ep, yol):
    import kapak_ciz
    n = len(ep["vakalar"]); N = [nesneler(v)[0] for v in reversed(ep["vakalar"])]
    kapak_ciz.ciz("kasakurgu", {"konu": f"{n} VAKA · {n} YALANCI", "kanca": "HEPSİNİ ÇÖZEBİLİR MİSİN?", "nesneler": list(dict.fromkeys(N)), "zemin": ep["no"] % 6}, yol, dikey=False)

# -*- coding: utf-8 -*-
"""Zor sözcüklerin en doğru okunuşunu arar (28 Ara 2026): her yazılışı birkaç tohumla okutur, kulak kaç kez doğru duydu sayar.
Kazanan yazılış ses.py → OKU sözlüğüne eklenir (yalnız sese gider, ekranda doğru yazılış kalır)."""
import os, sys, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import ses
K, Q = ses.Klon(hizli=True), ses.Kulak(); t0 = time.time()
C = {"Bakalım {} ne durumda, sıkı tutunun!": {"Iğdır": ["Iğdır", "Iıdır", "Iydır", "Iğğdır", "Iı dır", "Ighdır"]},
     "Hoş geldin {}, sefalar getirdin!": {"Tuğba": ["Tuğba", "Tuuba", "Tuvba"], "Tuba": ["Tuba", "Tubaa"], "Müslüm": ["Müslüm", "Müsslüm"], "Kevser": ["Kevser", "Kevsser", "Kevserr"], "Volkan": ["Volkan", "Volkann"], "Yakup": ["Yakup", "Yaakup", "Yakub"], "Necati": ["Necati", "Necaati"], "Hilmi": ["Hilmi", "Hillmi"], "Ebru": ["Ebru", "Eebru"], "Yavuz": ["Yavuz", "Yaavuz"]}}
for cu, S in C.items():
    for hedef, Y in S.items():
        for y in Y:
            d = 0; D = []
            for i in range(3 if hedef != "Iğdır" else 5):
                U, _ = K.birim(ses.okunus(cu.format(y)) if hedef == y else cu.format(y), "sicak" if "geldin" in cu else "cosku", tohum=900 + 37 * i); m = Q.duy(ses.uclar(K.dalga(U, "sicak"))); h = ses.sade(m).split(); g = any(w.startswith(ses.sade(hedef)) for w in h); d += g; D.append(m[:46])
            print(f"{hedef:8} ← {y:8} {d}/{len(D)}  {' | '.join(D)}   [{time.time() - t0:.0f} sn]", flush=True)

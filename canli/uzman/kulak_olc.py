# -*- coding: utf-8 -*-
"""Canlı konuşma denetiminin hızı: kulağın pencere boyu kısaltılınca doğruluk ve süre ne oluyor (28 Ara 2026)"""
import json, os, random, sys, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import ses, kirp
H = f"{ses.KOK}/canli/sunucu/uzman_ses"; J = json.load(open(H + ".json")); B = open(H + ".bin", "rb").read(); R = json.load(open(f"{ses.BURA}/ses_rapor.json", encoding="utf-8")); random.seed(4)
K = random.sample([k for k in J if k in R and 1.2 < R[k]["sure"] < 4.5 and R[k]["puan"] > .97], 24); X = {k: kirp.coz(B[J[k][0]:J[k][0] + J[k][1]], 16000) for k in K}
for model in ("small", "large-v3-turbo"):
    Q = ses.Kulak(model); Q.duy(X[K[0]], 16000)
    for pen, isin in ((None, 5), (None, 1), (12, 1), (8, 1), (6, 1)):
        t = time.time(); P = []; kay = 0
        for k in K:
            try: y = Q.duy(X[k], 16000, pencere=pen, isin=isin)
            except Exception as e: print(model, pen, "olmadı:", str(e)[:120]); break
            r, z = Q.puan(R[k]["metin"], y); P.append(r); kay += r < .86
        if len(P) == len(K): print(f"{model:15} pencere {pen} ışın {isin}: {(time.time() - t) / len(K):.2f} sn/cümle, ortalama %{100 * sum(P) / len(P):.1f}, eşik altı {kay}/{len(K)}", flush=True)

# Oy sayımı ve bütün turnuvanın uçtan uca denemesi (internet yok, uydurma yorumlar)
import sezon, yap, lezzet_film as film, random, datetime as dt
A = ("adana", "urfa"); q = lambda m, c=A: sezon.secim_oyu(m, c)
for m, b in [("1", ("adana", 0)), ("2!!", ("adana", 1)), ("Oyum 5", ("urfa", 1)), ("01", None), ("63", None), ("Adana kebap", ("adana", 0)), ("adana kebabı tabi", ("adana", 0)), ("ADANA KEBABI", ("adana", 0)), ("ÇİĞ KÖFTE", ("urfa", 0)), ("cigkofte", ("urfa", 0)), ("CİĞER KEBABI", ("urfa", 1)), ("ciğer", ("urfa", 1)), ("patlıcanlı kebap", ("urfa", 2)), ("Urfa kebap", ("urfa", None)), ("URFA", ("urfa", None)), ("Şanlıurfa", ("urfa", None)), ("SANLIURFA", ("urfa", None)), ("şanlıurfa çiğköfte", ("urfa", 0)), ("1 veya 4", None), ("İçli köfte", ("adana", 2)), ("bici bici ya da çiğ köfte", None), ("güzel video", None), ("4️⃣", ("urfa", 0))]: assert q(m) == b, (m, q(m), b)
for c, L in [(("antep", "hatay"), [("Gaziantep", ("antep", None)), ("GAZİANTEP", ("antep", None)), ("KÜNEFE", ("hatay", 0)), ("lahmacun", ("antep", 2)), ("hatay künefesi", ("hatay", 0))]), (("bursa", "kayseri"), [("İskender", ("bursa", 0)), ("mantı", ("kayseri", 0)), ("MANTI", ("kayseri", 0)), ("Kayseri pastırması", ("kayseri", 1))]), (("trabzon", "rize"), [("Kuymak", ("trabzon", 1)), ("mıhlama", ("rize", 0)), ("KURU FASULYE", ("rize", 1)), ("simit", ("rize", 2))])]:
    for m, b in L:
        if b: assert q(m, c) == b, (m, q(m, c), b)
assert sezon.destek_oyu("ADANA!!", ["adana", "hatay"], {"adana": 0, "hatay": 0}) == "adana"; assert sezon.destek_oyu("adana hatay", ["adana", "hatay"], {"adana": 0, "hatay": 0}) is None
o, t = sezon.ceyrek_say([("x", "selam"), ("x", "1"), ("x", "4"), ("y", "urfa"), ("z", "2")], A); assert o == {"adana": [1, 1, 0], "urfa": [0, 0, 0]} and t == {"adana": 2, "urfa": 1}
kz = {}
for T in range(60):
    r = random.Random(T); d = {"yapilan": {}, "secilen": {}, "kazanan": {}}
    say = lambda kid, son: [(str(j), r.choice(["1", "2", "3", "4", "5", "6"] + list(sezon.IL))) for j in range(r.choice([0, 0, 1, 3, 8, 40]))]
    for gun, (tur, no) in sezon.TAKVIM.items():
        yap.hazirla(gun, d, say); V = film.Film(tur, no, d); b, a, e = yap.metin(tur, no, d); assert len(b) <= 100, (len(b), b); assert len(a) < 4900
        V.kur(lambda m: .35 + len(m) / 15.5); assert V.sure < 85, V.sure; d["yapilan"][f"{tur}{no}"] = "k"
        if V.D: d["kazanan"][f"{tur}{no}"] = V.il[V.D.kazanan]
        if T == 0: print(gun, tur, no, f"{V.sure:.0f} sn", b)
    kz[d["kazanan"]["final0"]] = kz.get(d["kazanan"]["final0"], 0) + 1
print("TAMAM", kz)

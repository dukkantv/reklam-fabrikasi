# Spiker metinleri: oynanmış maçın olaylarından kendiliğinden yazılır (her maç farklı). Söz: (başlama sn, öncelik, metin)
import random
from bilgi import SIMGE, SAYI, guzel, ek
SIRA = ["birinci", "ikinci", "üçüncü", "dördüncü", "beşinci", "altıncı", "yedinci", "sekizinci", "dokuzuncu", "onuncu"]
def yaz_sayi(n):
    if n < 11: return SAYI[n]
    on = ["", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan"]; y = n // 100; return " ".join(x.strip() for x in (("" if y < 2 else SAYI[y]) + (" yüz" if y else ""), on[n // 10 % 10], SAYI[n % 10] if n % 10 else "") if x.strip()).strip()
def sure(m): return .35 + len(m) / 14.2


def sozler(V, tohum, baskent):
    h, S = V.h, V.S; R = random.Random(tohum); il = h.tur == "il"; A = lambda i: guzel(h.uye[i][1], h.tur); o = "il" if il else "ülke"; L = []; son = {}
    def sec(k, *v):
        j = [x for x in v if x not in son.get(k, [])] or list(v); x = R.choice(j); son.setdefault(k, []).append(x); son[k] = son[k][-(len(v) - 1):] if len(v) > 1 else []; return x
    def liste(v): v = [A(x) for x in v]; return v[0] if len(v) == 1 else ", ".join(v[:-1]) + " ve " + v[-1]
    yer = V.yer; n = yaz_sayi(h.M)
    L += [(.2, 9, f"{yer} kapışıyor! {n.capitalize()} {o}, tek harita, tek şampiyon!"), (S.giris + 2.2, 9, f"Kural çok basit. Kum saati bitince, en küçük toprağı kalan elenir. Toprağı da komşularına dağılır."),
          (S.giris + 9.5, 7, f"Büyük küçük fark etmez, küçükler daha hırslı saldırır. {'Senin ilin' if il else 'Senin takımın'} hangisi? Hemen yorumlara yaz!")]
    kalan = h.M; elenen = 0; ilk_t = True; lid = 0
    for t, tip, x in S.olay:
        p = S.pay[min(S.kare - 1, int(t * 30))]; r = sorted(range(h.M), key=lambda i: -p[i])
        if tip == "lider" and t > S.giris + 18:
            lid += 1; b = A(x); L.append((t + .4, 3 if lid > 3 else 5, sec("lider", f"Zirve değişti! Yeni lider {b}!", f"{b} öne geçti!", f"Ve {b} zirveye oturdu!", f"Haritanın en büyüğü artık {b}!", f"{b} durdurulamıyor, liderlik onda!", f"Dikkat, {b} birinciliği aldı!")))
        elif tip == "tehlike":
            z = x[:2] if len(x) < 5 else x[:3]; L.append((t + .2, 7, sec("teh", f"Son on saniye! {liste(z)} tehlikede!", f"Kum bitiyor! {liste(z)} dayanabilecek mi?", f"Süre azalıyor! {liste(z)} uçurumun kenarında!", f"Son saniyeler! {liste(z)}, biriniz gidiyor!" if len(x) == 2 else f"Son saniyeler! {liste(z)} toprak kapmak zorunda!")))
        elif tip == "elendi":
            v, kalan = x
            if len(v) == 1:
                b = A(v[0]); m = sec("el", f"Süre doldu! {b} elendi!", f"Ve elenen {o}: {b}!", f"{b} haritadan silindi!", f"{ek(b, 'e')} veda ediyoruz!", f"Kum saati {ek(b, 'e')} acımadı! {b} elendi!", f"Bitti! {ek(b, 'in')} macerası burada sona erdi!")
            else: m = f"Süre doldu! Bu turda {yaz_sayi(len(v))} {o} birden elendi! " + (f"Aralarında {liste(sorted(v, key=lambda i: -S.alan0[i])[:3])} da var." if len(v) > 3 else f"{liste(v)}, güle güle!")
            L.append((t + .15, 10, m))
            if kalan == 2: f = [i for i in range(h.M) if S.pay[min(S.kare - 1, int(t * 30) + 60)][i] > 0][:2]; L.append((t + 4.2, 9, f"Ve büyük final! {A(f[0])} ile {A(f[1])} karşı karşıya! Hangisi kazanır? Yorumlara yaz!"))
            elif kalan == 1: L.pop()
            elif kalan in (3, 5, 10, 20, 50, 100): L.append((t + sure(m) + .5, 6, sec("kal", f"Geriye sadece {yaz_sayi(kalan)} {o} kaldı!", f"Artık son {yaz_sayi(kalan)} {o} içindeyiz!")))
        elif tip == "cark":
            b = A(x[0]); L.append((t + .1, 8, sec("ck", "Kader çarkı dönüyor!", "Ve çark geliyor! Bakalım kime çıkacak?", "Şimdi kader çarkı! Şans kime gülecek?")))
            L.append((t + 4.7, 9, (sec("ch", f"{b}! On üç saniye boyunca çift güç!", f"Çark {b} dedi! Hücum gücü ikiye katlandı!", f"{b} için hücum zamanı! Çift güç onda!") if x[1] == "hucum" else sec("ckl", f"{b} kalkanı kaptı! On üç saniye kimse geçemez!", f"Çark {b} dedi! Kalkan artık onda!"))))
        elif tip == "donus": L.append((t, 10, "Durun, bitmedi! Şimdi geri dönüş çarkı! Elenenlerden biri oyuna dönüyor!"))
        elif tip == "dondu": b = A(x); L.append((t - .9, 10, sec("dn", f"İnanılmaz! {b} geri döndü!")))
        elif tip == "sampiyon":
            b = A(x); s1 = f"{SIMGE[h.uye[x][0]]} şehri {b}" if il else b
            L += [(t + .1, 10, f"Bitti! Şampiyon {b}!"), (t + 3.4, 9, (f"{s1}, bütün rakiplerini geride bıraktı!" if il else f"{b}, bütün haritayı tek renge boyadı!")), (t + 7.8, 9, V.kapanis)]
    # boşluk doldurucular: her ili/ülkeyi en az bir kez an
    an_ = list(range(h.M)); R.shuffle(an_); an_ = an_ if h.M < 30 else sorted(an_, key=lambda i: -S.alan0[i] * R.random())
    L.sort(key=lambda a: (-a[1], a[0])); D = []
    def sigar(t, m, pay=.25): return all(t + sure(m) + pay < a or t > b + pay for a, b, _ in D)
    for t, q, m in L:
        for k in (0, .4, .8, 1.3) if q < 9 else (0, .3, .6, 1., 1.5, 2., 2.6):
            if sigar(t + k, m, .12): D.append((t + k, t + k + sure(m), m)); break
    t = S.giris + 16; anilan = set()
    while t < S.bit - 14:
        D.sort(); bos = next((b for a, b, _ in D if a - .3 <= t <= b + .5), None)
        if bos: t = bos + .8; continue
        sonra = min([a for a, _, _ in D if a > t], default=S.bit); p = S.pay[int(t * 30)]; r = [i for i in sorted(range(h.M), key=lambda i: -p[i]) if p[i] > 0]; can = [i for i in an_ if p[i] > 0 and i not in anilan]
        if sonra - t < 4.5: t = sonra + .1; continue
        m = None
        if can and R.random() < .8:
            i = can[0]; b = A(i); y = r.index(i); q = S.pay[max(0, int((t - 14) * 30))][i]; yon = p[i] / max(q, 1); et = f"{SIMGE[h.uye[i][0]]} şehri {b}" if il else (f"Başkenti {baskent[h.uye[i][0]]} olan {b}" if h.uye[i][0] in baskent and baskent[h.uye[i][0]] != b and R.random() < .55 else b)
            buy = sec("buy", ", büyümeye devam ediyor", ", hızla genişliyor", " ve hâlâ saldırıyor", ", keyfi yerinde") if yon > 1.12 else sec("kuc", ", ama toprak kaybediyor", ", ama geri çekiliyor", " ve zor anlar yaşıyor") if yon < .88 else ""
            m = sec("kal2", f"{et}, şu an {SIRA[y]} sırada{buy}.", f"{et} {SIRA[y]} sırada{buy}.", f"Gelelim {b} cephesine! Şu an {SIRA[y]} sırada{buy}.", f"{et}! Sıralamada {SIRA[y]}{buy}.") if y < 10 else f"{et}, " + ( sec("alt", "alt sıralarda, acele etmesi lazım!", "zor durumda ama hâlâ hayatta!", "ayakta kalmaya çalışıyor.", "sessizce direniyor."))
            anilan.add(i)
        elif len(r) > 2:
            a, b = A(r[0]), A(r[1]); fark = p[r[0]] / max(1, p[r[1]]); m = sec("bos", f"Zirvede {a} var, hemen arkasında {b}.", f"{a} ile {b} arasında kıyasıya bir yarış var!" if fark < 1.3 else f"{a} farkı açıyor, durduran yok!", f"Bu gidişle {A(r[-1])} bir sonraki turu göremeyebilir.", f"Sence şampiyon {a} mı olur, yoksa sürpriz mi çıkar?" if a[-1] in "aı" else f"Sence kim kazanır? Tahminini şimdi yaz!", "Sınırlar her saniye değişiyor, gözünü ayırma!", f"{b} fırsat kolluyor, {ek(a, 'in')} işi kolay değil.")
        else: a, b = A(r[0]), A(r[1]); m = sec("fin", f"{a} bastırıyor, {b} direniyor!", "Final nefes kesiyor!", f"Şu an önde olan {a}!", "Son kum tanelerine kadar belli olmaz!")
        if m and sure(m) + .5 < sonra - t: D.append((t, t + sure(m), m)); t += sure(m) + (R.uniform(1.6, 3.8) if h.M < 60 else R.uniform(5, 9))       # kalabalık haritada söz sayısı makul kalsın
        else: t += 1.5
    return sorted((round(a, 2), m) for a, _, m in D)

# -*- coding: utf-8 -*-
"""Klon sesin Türkçe lugatı (29 Ara 2026, Levent: "Türkçe lugatını ve Türkçe konuşmasını geliştir").
Yalnız SESE giden yazıyı değiştirir; ekrandaki yazılar olduğu gibi kalır. Yanlış okunan yeni bir kelime çıkarsa SOZLUK'e bir satır ekle:
hemen bütün kanallarda (videolar + canlı yayın sunucusu) düzelir, çünkü hepsi turkce_sayi.duzelt'ten geçer.
  python turkce_sozluk.py            → denemeleri çalıştırır"""
import re, unicodedata

# yazılışı (küçük harf) → ağızdan çıkışı
SOZLUK = {
    # uygulama ve markalar
    "google": "gugıl", "youtube": "yutup", "youtuber": "yutubır", "shorts": "şorts", "whatsapp": "vatsap", "instagram": "instagram", "facebook": "feysbuk",
    "tiktok": "tik tok", "twitter": "tivitır", "iphone": "ayfon", "ipad": "aypet", "icloud": "ayklaud", "ios": "ay o es", "imessage": "aymesıc", "ifixit": "ayfiksit",
    "bluetooth": "blutut", "wifi": "vayfay", "reels": "rils", "chatgpt": "çet ci pi ti", "openai": "opın ey ay", "claude": "klod", "gemini": "cemınay",
    "anthropic": "entropik", "microsoft": "maykrosoft", "windows": "vindovs", "word": "vörd", "excel": "eksel", "apple": "epıl", "samsung": "samsung", "galaxy": "galaksi",
    "xiaomi": "şaomi", "huawei": "huavey", "chrome": "krom", "chromebook": "krombuk", "gmail": "cimeyl", "netflix": "netfliks", "spotify": "sıpotifay", "authenticator": "otentikeytır",
    "techradar": "tekradar", "slashgear": "sılaşgir", "discord": "diskord", "twitch": "tuviç", "linkedin": "linkdin", "paypal": "peypal", "linux": "linuks",
    # teknoloji ve gündelik yabancı sözler
    "hacker": "hekır", "hack": "hek", "deepfake": "dipfeyk", "phishing": "fişing", "spam": "sıpem", "hashtag": "heştek", "online": "onlayn", "offline": "oflayn",
    "email": "imeyl", "mail": "meyl", "link": "link", "like": "layk", "live": "layv", "story": "sıtori", "scooter": "skutır", "watt": "vat", "full": "ful", "show": "şov", "esim": "i sim",
    "update": "apdeyt", "backup": "bekap", "cookie": "kuki", "cloud": "klaud", "screenshot": "sıkrinşot", "bluescreen": "bluskrin", "powerbank": "pavırbenk", "laptop": "leptop", "web": "veb", "website": "vebsayt",
    "wat": "vat", "play": "pley", "store": "stor", "studio": "stüdyo", "analytics": "enelitiks", "protect": "protekt", "pixel": "piksel", "photoshop": "fotoşop", "face": "feys", "magic": "mecik", "editor": "editör",
    "passkey": "peski", "passwords": "pesvördz", "history": "hıstori", "maps": "meps", "out": "aut", "race": "reys", "wikipedia": "vikipedi",
    # tarih ve yabancı kişi/yer adları
    "louis": "lui", "catherine": "katerin", "elizabeth": "elizabet", "busbecq": "busbek", "gerlach": "gerlah", "dernschwam": "dernşvam", "angiolello": "ancolello",
    "hapgood": "hepgud", "mcintosh": "mekintoş", "wilhelm": "vilhelm", "charles": "çarls", "shakespeare": "şekspir", "washington": "vaşington", "new": "nü", "york": "york", "michigan": "mişıgın",
    "einstein": "aynştayn", "thomas": "tomas", "jonathan": "conıtın", "ohio": "ohayo", "purdue": "pördü", "northeastern": "nortistırn", "ever": "evır", "given": "givın", "stonehenge": "stonhenc", "voynich": "voyniç",
    "schliemann": "şliman", "kangxi": "kangşi", "medici": "mediçi", "bordeaux": "bordo",
    # büyük harfli kısaltmalar: yerleşik söylenişi harf harf okunuşundan farklı olanlar
    "vpn": "vi pi en", "gps": "ci pi es", "usb": "u se be", "ip": "ay pi", "cv": "si vi", "vip": "vi ay pi", "dm": "di em", "hr": "eyç ar", "id": "ay di", "fbi": "ef bi ay", "cia": "si ay ey",
    "nasa": "nasa", "qr": "kü ar", "faq": "ef ey kü", "imei": "imey", "lcd": "el ce de", "led": "led", "oled": "oled", "sms": "es em es", "pdf": "pe de fe", "ai": "ey ay", "pc": "pi si", "tv": "te ve",
    "ftc": "ef ti si", "nist": "nist", "wpa": "ve pe a", "wps": "ve pe se", "wep": "vep", "asus": "asus", "iban": "iban", "pin": "pin", "sim": "sim", "ram": "ram", "pos": "pos", "nfc": "en ef si", "atm": "a te me",
    "sgk": "se ge ka", "abd": "a be de", "tir": "tır", "aipa": "ay pa", "umsl": "yu em es el", "fcc": "ef si si", "nsa": "en es ey", "cisa": "siza", "bbc": "bi bi si", "cnn": "si en en", "ufo": "ufo", "dna": "de ne a", "gb": "gigabayt", "mb": "megabayt",
}
# kesme işaretsiz ek alınca da tanınanlar: hashtagleri → heştekleri, laptopun → leptopun, watlık → vatlık (30 Ara 2026)
EKLI = re.compile(r"(hashtag|laptop|watt?|spam|hacker|hack|shorts|scooter|email|mail|backup|screenshot|powerbank|deepfake|youtuber|website|passkey)"
                  r"((?:l[ae]|l[ıiuü]|s[ıiuü]|[dt][ae]|[ıiuü]|[ae](?![a-zçğıöşü])|y[aeıiuü]|c[ıiuü])[a-zçğıöşü]*)")
# yalnız büyük harfle yazılınca kısaltma sayılanlar (küçük yazılınca Türkçe ya da başka bir kelime olabilir)
YALNIZ_BUYUK = {"ip", "id", "hr", "dm", "ai", "tir", "pos", "sim", "pin", "ram", "led", "wep", "nist", "pc", "gb", "mb"}
HARF_ADI = dict(zip("ABCÇDEFGĞHIİJKLMNOÖPQRSŞTUÜVWXYZ", ["a", "be", "ce", "çe", "de", "e", "fe", "ge", "yumuşak ge", "he", "ı", "i", "je", "ka", "le", "me", "ne", "o", "ö",
                "pe", "kü", "re", "se", "şe", "te", "u", "ü", "ve", "dabılyu", "iks", "ye", "ze"]))
IKI_HARFLI = set("VE NE BU ŞU DE DA Kİ EN AÇ AL EV İŞ ON İL AT AZ ÇÖ İÇ İP ET SU AY OY OL ÖL ÜÇ YA HA EL AĞ AK İN UN OK AŞ EŞ IŞ UÇ ÖN ÖZ TA Mİ MI MU MÜ BE HE Sİ".split())
NOKTALI = [(r"\bHz\.", "Hazreti"), (r"\bDr\.", "Doktor"), (r"\bProf\.", "Profesör"), (r"\bDoç\.", "Doçent"), (r"\bAv\.(?=\s+[A-ZÇĞİÖŞÜ])", "Avukat"), (r"\bSn\.(?=\s+[A-ZÇĞİÖŞÜ])", "Sayın"),
           (r"\b[Bb]kz\.", "bakınız"), (r"\b[Öö]rn\.", "örneğin"), (r"\b[Yy]y\.", "yüzyıl"), (r"\bNo[.:]\s?(?=\d)", "numara "), (r"\bAlb\.", "Albay"), (r"\bGen\.(?=\s+[A-ZÇĞİÖŞÜ])", "General"),
           (r"\b[Yy]akl\.", "yaklaşık"), (r"\b[Dd]k\.", "dakika"), (r"\bMah\.", "Mahallesi"), (r"\bCad\.", "Caddesi")]
AYLAR = ["", "Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
UNLU, KALIN, YUVARLAK, SERT = "aeıioöuüâîû", "aıouâû", "oöuüû", "fstkçşhp"


def kucuk(m):
    """Türkçe küçük harf: I→ı, İ→i. Python'un (ve ses modelinin) kendi küçültmesi "Işık"ı "işık" yapıyordu."""
    return unicodedata.normalize("NFC", m).replace("İ", "i").replace("I", "ı").lower().replace("i\u0307", "i")


def ekle(kelime, ek):
    """Eki, kelimenin SÖYLENİŞİNE uydurup yapıştırır: (lira, ye) → liraya, (kilometre, lik) → kilometrelik, (dört, ü) → dördü."""
    if not ek:
        return kelime
    ek = kucuk(ek); k = kucuk(kelime); unluler = [c for c in k if c in UNLU]
    if not unluler:
        return kelime + ek
    son = unluler[-1]; unlu_biter = k[-1] in UNLU
    if not unlu_biter and len(ek) > 1 and ek[0] in "yns" and (ek[1] in UNLU or ek[0] == "y"):
        ek = ek[1:]      # kaynaştırma harfi gereksiz: (gigabayt, ye) → gigabayta
    elif unlu_biter and ek[0] in UNLU:
        ek = ek[1:] if re.match(r"[ıiuü]m", ek) else ("n" if re.match(r"[ıiuü]n", ek) else "y") + ek
    ki = ek.endswith("ki") and len(ek) > 2
    ek = ek[:-2] if ki else ek
    if ek[:1] in ("d", "t") and ek[1:2] and ek[1] in UNLU:
        ek = ("t" if k[-1] in SERT else "d") + ek[1:]
    elif ek[:1] in ("c", "ç") and ek[1:2] and ek[1] in UNLU:
        ek = ("ç" if k[-1] in SERT else "c") + ek[1:]
    y = ""
    for c in ek:
        if c in "ae":
            c = "a" if son in KALIN else "e"
        elif c in "ıiuü":
            c = ("u" if son in YUVARLAK else "ı") if son in KALIN else ("ü" if son in YUVARLAK else "i")
        if c in UNLU:
            son = c
        y += c
    if y[0] in UNLU:      # sert ünsüz yumuşaması
        kelime = re.sub(r"dört$", "dörd", kelime); kelime = re.sub(r"(?i)yutup$", "yutub", kelime); kelime = re.sub(r"heştek$", "heşteg", kelime)
    return kelime + y + ("ki" if ki else "")


def _okunur(s):
    """Büyük harfli dizi kelime gibi okunabilir mi (TÜİK, CİMER, UYAP) yoksa harf harf mi (BDDK, PTT)?"""
    if len(s) > 5:
        return True
    if len(s) <= 2:
        return s in IKI_HARFLI
    U = "[AEIİOÖUÜ]"; S = "[BCÇDFGĞHJKLMNPRSŞTVYZ]"
    if len(s) == 3:
        return bool(re.fullmatch(f"{S}{U}{S}|{U}{S}{U}|{S}{U}{U}|{U}[LNRSŞ][TKÇ]", s))
    return bool(re.fullmatch(f"(?:[KTPBDGFS][RLTP](?={U}))?(?:{S}?{U})(?:{S}{{0,2}}{U})*(?:{S}|[LNRSŞ][TKÇS])?", s))


def _kelime(m):
    k, ek = m.group(1), m.group(2) or ""; a = k.lower().replace("i̇", "i").replace("ı", "i"); buyuk = len(k) > 1 and k == k.upper() and k != k.lower()
    if a in SOZLUK and (buyuk or a not in YALNIZ_BUYUK) and not re.search("[çğöşüâîûÇĞÖŞÜ]", k):
        return ekle(SOZLUK[a], ek)
    e = None if buyuk or ek else EKLI.fullmatch(kucuk(k))
    if e:
        return ekle(SOZLUK[e.group(1)], e.group(2))
    if buyuk and not _okunur(k):
        return ekle(" ".join(HARF_ADI.get(c, c) for c in k), ek)
    if len(k) == 1 and k in "BCÇDFGHJKLMNPRSŞTVYZQWX":
        return ekle(HARF_ADI[k], ek)
    return k + ek


def once(t):
    """rakamlardan önce: yazı temizliği, noktalı kısaltmalar, gün.ay.yıl, saat 19.30, kesir, eksi"""
    t = unicodedata.normalize("NFC", t); t = re.sub(r"[’`´‘]", "'", t); t = re.sub(r"[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200b-\u200d]", "", t)
    t = re.sub(r"\[[A-Za-z ]{3,24}\]", " ", t)      # [excited] gibi ElevenLabs ton etiketleri okunmaz
    t = re.sub(r"(?<=[a-zçğıöşüâîû])-(y?[ıiuü])(?=\s+[A-ZÇĞİÖŞÜa-zçğıöşü])", r"\1", t)      # Nizam-ı Cedid → Nizamı Cedid
    for k, v in NOKTALI:
        t = re.sub(k, v, t)
    for k, v in (("vb", "ve benzeri"), ("vs", "vesaire"), ("vd", "ve diğerleri")):
        t = re.sub(rf"\b{k}\.(?=\s*$|\s+[A-ZÇĞİÖŞÜ])", v + ".", t); t = re.sub(rf"\b{k}\.", v, t)
    t = re.sub(r"\b(\d{1,2})[./](\d{1,2})[./](\d{4})\b", lambda m: f"{int(m[1])} {AYLAR[int(m[2])]} {m[3]}" if 1 <= int(m[2]) <= 12 and 1 <= int(m[1]) <= 31 else m[0], t)
    t = re.sub(r"(?i)\b(saat(?:ler)?\s+)([01]?\d|2[0-4])\.([0-5]\d)\b", r"\1\2:\3", t)
    t = re.sub(r"\b([01]?\d|2[0-3])\.([0-5]\d)(?='(?:[dt][ae]|[dt][ae]n|[dt][ae]ki)\b)", r"\1:\2", t)
    t = re.sub(r"\b24/7\b", "yirmi dört saat", t)
    t = re.sub(r"(?<![\w.,])[-−](?=\d)", "eksi ", t); t = re.sub(r"(?i)\bwi-?\s?fi\b", "wifi", t); t = re.sub(r"(?i)\be-(?=(?:posta|devlet|imza|ticaret|mail|okul|nabız|fatura)\b)", "e ", t); t = re.sub(r"(?i)\be mail\b", "email", t)
    return t


def sonra(t):
    """rakamlardan sonra: yabancı söz, kısaltma, kesme işareti, okunmayan işaretler"""
    t = re.sub(r"([A-Za-zÇĞİÖŞÜçğıöşüâîûÂÎÛ]+)(?:'([a-zçğıöşü]+))?(?![A-Za-zÇĞİÖŞÜçğıöşüâîûÂÎÛ])", _kelime, t)
    t = re.sub(r"(?<=\w)'(?=\w)", "", t); t = re.sub(r"[\"“”«»'*_#]", "", t); t = re.sub(r"\s*[()\[\]]\s*", ", ", t); t = re.sub(r"(?<=[a-zçğıöşü])-(?=[a-zçğıöşü])", " ", t)
    t = re.sub(r"\s*/\s*", " ", t); t = re.sub(r"(?:,\s*)+(?=[,.!?])|^\s*,\s*", "", t); return re.sub(r"\s{2,}", " ", t).strip()


SAPKA = True      # False: "hikâye" → "hikaye"


def noktala(metin):
    """Chatterbox'ın punc_norm'unun yerine geçer. Asıl fark: cümle başını İngilizce kuralla büyütüp küçültmez (ı/i karışmaz)."""
    t = kucuk(" ".join(metin.split()))
    if not t:
        return "."
    for a, b in (("...", ", "), ("…", ", "), (":", ","), (" - ", ", "), (";", ","), ("—", ", "), ("–", ", "), (" ,", ","), ("!?", "?"), ("?!", "?")):
        t = t.replace(a, b)
    if not SAPKA:
        t = t.translate(str.maketrans("âîû", "aiu"))
    t = re.sub(r"\s+", " ", t).strip(); t = re.sub(r"[,\s]+$", "", t)
    return t if t and t[-1] in ".!?" else t + "."


def modele_tak():
    """ses modelinin kendi yazı düzelticisini Türkçe olanla değiştirir (bir kez çağırmak yeter)"""
    import chatterbox.mtl_tts as c
    c.punc_norm = noktala


if __name__ == "__main__":
    from turkce_sayi import duzelt
    H = 0
    for a, b in [("29 Mayıs 1453'te II. Mehmet", "yirmi dokuz Mayıs bin dört yüz elli üçte İkinci Mehmet"), ("29.10.1923 günü", "yirmi dokuz Ekim bin dokuz yüz yirmi üç günü"),
                 ("Saat 19.30'da ve 20:00'de", "Saat on dokuz otuzda ve yirmide"), ("500 TL'ye 10 GB'lık", "beş yüz liraya on gigabaytlık"), ("5 km'lik yol", "beş kilometrelik yol"), ("1,5 milyon", "bir buçuk milyon"), ("%40'ı", "yüzde kırkı"),
                 ("1934'ü", "bin dokuz yüz otuz dördü"), ("4'üncü", "dördüncü"), ("WhatsApp'ı ve YouTube'un", "vatsapı ve yutubun"), ("IBAN'ına, BDDK'nın, TÜİK'e", "ibanına, be de de kanın, TÜİKe"), ("Hz. Ali vb. kişiler", "Hazreti Ali ve benzeri kişiler"),
                 ("M.Ö. 2560 yılında", "milattan önce iki bin beş yüz altmış yılında"), ("ÇOK DİKKAT KRİTİK SOL", "ÇOK DİKKAT KRİTİK SOL"), ("sıcaklık -5°C oldu", "sıcaklık eksi beş derece oldu"), ("Wi-Fi'ye", "vayfaya"), ("90 km/sa", "saatte doksan kilometre"),
                 ("1914-1918", "bin dokuz yüz on dört ile bin dokuz yüz on sekiz"), ("İstanbul'un", "İstanbulun"), ("5G ve 4K", "beş ge ve dört ka"), ("1/3'ü", "üçte biri"), ("0,5 puan", "sıfır virgül beş puan"), ("ABD'nin SMS'leri", "a be denin es em esleri"),
                 ("Kapıyı aç, pin düştü, sim siyah", "Kapıyı aç, pin düştü, sim siyah"), ("19. yüzyılda 3. Selim", "on dokuzuncu yüzyılda Üçüncü Selim"), ("1.500.000 TL", "bir milyon beş yüz bin lira"), ("3,25", "üç virgül yirmi beş"), ("Aynı hashtagi, hashtagleri ve laptopun yüz watlık aleti", "Aynı heştegi, heştekleri ve leptopun yüz vatlık aleti"), ("hacklendi, maile bak, Mailini aç", "heklendi, meyle bak, meylini aç"),
                 ("Play Store'da, YouTube Studio'nun", "pley storda, yutup stüdyonun"), ("Einstein'ın, Face ID'ye", "aynştaynın, feys ay diye"), ("[excited] Nizam-ı Cedid *tek* yol", "Nizamı Cedid tek yol")]:
        s = duzelt(a); ok = s == b; H += not ok; print("  " if ok else "HATA", a, "→", s, "" if ok else f"(beklenen: {b})")
        assert duzelt(s) == s, ("ikinci geçişte değişiyor", s, duzelt(s))
    for a, b in [("Isparta", "ısparta."), ("iki İzmir IŞIK", "iki izmir ışık."), ("Peki ya sonra…", "peki ya sonra.")]:
        s = noktala(a); H += s != b; print("  " if s == b else "HATA", a, "→", s)
    raise SystemExit(H)

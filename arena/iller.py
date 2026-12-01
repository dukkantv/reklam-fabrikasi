# 81 il: plaka, ekranda görünecek ad (uzun adlar kısaltıldı)
ILLER = [
    ("01", "ADANA"), ("02", "ADIYAMAN"), ("03", "AFYON"), ("04", "AĞRI"), ("05", "AMASYA"), ("06", "ANKARA"),
    ("07", "ANTALYA"), ("08", "ARTVİN"), ("09", "AYDIN"), ("10", "BALIKESİR"), ("11", "BİLECİK"), ("12", "BİNGÖL"),
    ("13", "BİTLİS"), ("14", "BOLU"), ("15", "BURDUR"), ("16", "BURSA"), ("17", "ÇANAKKALE"), ("18", "ÇANKIRI"),
    ("19", "ÇORUM"), ("20", "DENİZLİ"), ("21", "DİYARBAKIR"), ("22", "EDİRNE"), ("23", "ELAZIĞ"), ("24", "ERZİNCAN"),
    ("25", "ERZURUM"), ("26", "ESKİŞEHİR"), ("27", "ANTEP"), ("28", "GİRESUN"), ("29", "GÜMÜŞHANE"), ("30", "HAKKARİ"),
    ("31", "HATAY"), ("32", "ISPARTA"), ("33", "MERSİN"), ("34", "İSTANBUL"), ("35", "İZMİR"), ("36", "KARS"),
    ("37", "KASTAMONU"), ("38", "KAYSERİ"), ("39", "KIRKLARELİ"), ("40", "KIRŞEHİR"), ("41", "KOCAELİ"), ("42", "KONYA"),
    ("43", "KÜTAHYA"), ("44", "MALATYA"), ("45", "MANİSA"), ("46", "MARAŞ"), ("47", "MARDİN"), ("48", "MUĞLA"),
    ("49", "MUŞ"), ("50", "NEVŞEHİR"), ("51", "NİĞDE"), ("52", "ORDU"), ("53", "RİZE"), ("54", "SAKARYA"),
    ("55", "SAMSUN"), ("56", "SİİRT"), ("57", "SİNOP"), ("58", "SİVAS"), ("59", "TEKİRDAĞ"), ("60", "TOKAT"),
    ("61", "TRABZON"), ("62", "TUNCELİ"), ("63", "URFA"), ("64", "UŞAK"), ("65", "VAN"), ("66", "YOZGAT"),
    ("67", "ZONGULDAK"), ("68", "AKSARAY"), ("69", "BAYBURT"), ("70", "KARAMAN"), ("71", "KIRIKKALE"), ("72", "BATMAN"),
    ("73", "ŞIRNAK"), ("74", "BARTIN"), ("75", "ARDAHAN"), ("76", "IĞDIR"), ("77", "YALOVA"), ("78", "KARABÜK"),
    ("79", "KİLİS"), ("80", "OSMANİYE"), ("81", "DÜZCE"),
]
assert len(ILLER) == 81
AD = {p: a for p, a in ILLER}

# Nüfusa göre büyükten küçüğe (yaklaşık, TÜİK). Başlıkta önce büyük/fanatik şehirler gösterilir (1 Ara 2026).
NUFUS_SIRA = ["34", "06", "35", "16", "07", "42", "01", "63", "27", "41", "33", "21", "31", "45", "38", "55", "10",
              "46", "65", "20", "54", "59", "48", "44", "25", "09", "72", "61", "47", "26", "58", "80", "73", "52", "43"]


def buyukten(plakalar):
    """Plakaları nüfusa göre sıralar (listede olmayanlar sona)."""
    return sorted(plakalar, key=lambda p: NUFUS_SIRA.index(p) if p in NUFUS_SIRA else 99 + int(p))


def etiket(ad):
    """'İZMİR' → 'izmir', 'TEKİRDAĞ' → 'tekirdag': aramada çalışan düz hashtag (Türkçe İ birleşik nokta hatası yok)."""
    tablo = str.maketrans("İIıÇçĞğÖöŞşÜü", "iiiccggoossuu")
    return ad.translate(tablo).lower().replace(" ", "")


def guzel(ad):
    """'İZMİR' → 'İzmir'"""
    return ad[0] + ad[1:].replace("I", "ı").replace("İ", "i").lower()


def mi(ad):
    """Soru eki ses uyumuyla: 'İzmir mi', 'Adana mı', 'Bolu mu', 'Ürgüp mü'."""
    for h in reversed(ad.lower()):
        if h in "aı":
            return "mı"
        if h in "ei":
            return "mi"
        if h in "ou":
            return "mu"
        if h in "öü":
            return "mü"
    return "mi"

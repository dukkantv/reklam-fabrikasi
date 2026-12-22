# 81 ilin herkesçe bilinen simgesi: anlatıcı "Kestane şekerinin şehri Bursa" diye anar (izleyici kendi ilini duysun).
SIMGE = {"01": "Kebabın", "02": "Nemrut Dağı'nın", "03": "Kaymağın ve sucuğun", "04": "Ağrı Dağı'nın", "05": "Elmanın ve Yalıboyu evlerinin", "06": "Başkentin ve Anıtkabir'in", "07": "Turizmin", "08": "Yemyeşil yaylaların", "09": "İncirin", "10": "Zeytinin ve höşmerimin",
 "11": "Osmanlı'nın kurulduğu toprakların", "12": "Yüzen adaların", "13": "Beş minarenin", "14": "Aşçıların ve Abant'ın", "15": "Göllerin ve ceviz ezmesinin", "16": "Kestane şekerinin ve İskender'in", "17": "Destanın ve Truva'nın", "18": "Tuz mağarasının", "19": "Leblebinin", "20": "Pamukkale'nin ve horozun",
 "21": "Karpuzun ve surların", "22": "Selimiye'nin ve ciğerin", "23": "Harput'un", "24": "Tulum peynirinin", "25": "Cağ kebabının ve Palandöken'in", "26": "Porsuk'un ve çiböreğin", "27": "Baklavanın ve fıstığın", "28": "Fındığın ve adanın", "29": "Pestilin ve kömenin", "30": "Cilo Dağları'nın",
 "31": "Künefenin", "32": "Gülün", "33": "Tantuninin", "34": "İki kıtanın", "35": "Boyozun ve kordonun", "36": "Ani'nin ve kaşarın", "37": "Pastırmanın ve ahşap konakların", "38": "Mantının ve Erciyes'in", "39": "Longoz ormanlarının", "40": "Ahiliğin",
 "41": "Pişmaniyenin", "42": "Mevlana'nın ve etliekmeğin", "43": "Çininin", "44": "Kayısının", "45": "Mesir macununun", "46": "Dondurmanın", "47": "Taş evlerin", "48": "Mavi koyların", "49": "Lalenin", "50": "Peribacalarının",
 "51": "Gazozun", "52": "Boztepe'nin ve fındığın", "53": "Çayın", "54": "Islama köftenin", "55": "Bandırma Vapuru'nun", "56": "Büryanın ve battaniyenin", "57": "Mantının ve en kuzey ucun", "58": "Kangalın", "59": "Köftenin", "60": "Tokat kebabının",
 "61": "Horonun ve hamsinin", "62": "Munzur'un", "63": "Göbeklitepe'nin ve isotun", "64": "Tarhananın", "65": "Van Gölü'nün ve kahvaltının", "66": "Testi kebabının", "67": "Kömürün", "68": "Ihlara Vadisi'nin", "69": "Dede Korkut'un", "70": "Elmanın ve Türkçenin",
 "71": "Kızılırmak'ın", "72": "Hasankeyf'in", "73": "Cudi'nin", "74": "Amasra'nın", "75": "Çıldır Gölü'nün", "76": "Kayısının ve Aras'ın", "77": "Kaplıcaların", "78": "Safranbolu'nun", "79": "Kilis tavanın", "80": "Yer fıstığının", "81": "Akçakoca'nın ve şelalelerin"}
OKU = {"ABD": "Amerika", "BAE": "Birleşik Arap Emirlikleri", "KKTC": "Kuzey Kıbrıs", "D. Kongo": "Demokratik Kongo", "K. Makedonya": "Kuzey Makedonya", "Dominik Cum.": "Dominik Cumhuriyeti"}
SAYI = "sıfır bir iki üç dört beş altı yedi sekiz dokuz on on_bir on_iki on_üç on_dört on_beş on_altı on_yedi on_sekiz".split()
def guzel(ad, tur="il"): return OKU.get(ad, ad) if tur != "il" else ad[0] + ad[1:].replace("I", "ı").replace("İ", "i").lower()
def _son(s): return next((h for h in reversed(s.lower().replace("â", "a").replace("î", "i").replace("û", "u")) if h in "aeıioöuüé"), "e")
def ek(ad, tur):
    """in: Bursa'nın · e: Bursa'ya · den: Bursa'dan"""
    v = _son(ad); kalin = v in "aıou"; unlu = ad[-1].lower() in "aeıioöuüé"; dar = {"a": "ı", "ı": "ı", "e": "i", "i": "i", "é": "i", "o": "u", "u": "u", "ö": "ü", "ü": "ü"}[v]
    if tur == "in": return f"{ad}'{'n' if unlu else ''}{dar}n"
    if tur == "e": return f"{ad}'{'y' if unlu else ''}{'a' if kalin else 'e'}"
    return f"{ad}'{'t' if ad[-1].lower() in 'fstkçşhp' else 'd'}{'a' if kalin else 'e'}n"

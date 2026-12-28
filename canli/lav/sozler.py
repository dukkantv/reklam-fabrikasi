# -*- coding: utf-8 -*-
"""Lav Kulesi (TikTok canlı oyunu) sunucu sözleri → canli/uzman/lav.json (28 Ara 2026). Bir söz bir nefes: en çok 90 harf."""
import json, os
C, S = "cosku", "sicak"
G = {
"lac": (C, ["Lav Kulesi açıldı! Sol ya da sağ yazın, lava düşmeyin!", "Yeni tırmanış başlıyor! Ayakkabılar bağlandıysa çıkıyoruz!", "Aşağıda lav, yukarıda zafer! Haydi başlayalım!", "Kule hazır, lav sıcak, sizi bekliyoruz!"]),
"lsec": (C, ["Sol mu, sağ mı? Yazın, yerinizi alın!", "Ortada kalan düşer, seçiminizi yazın!", "Karar zamanı! Solu ya da sağı yazın!", "Zemin sizi bekliyor, sol mu sağ mı?", "Düşünün, yazın, zıplayın!"]),
"lson": (C, ["Son saniyeler! Ortada kalmayın!", "Çabuk, çabuk! Zemin dayanmıyor!", "Kararsızlar, lav size bakıyor!", "Şimdi yazmazsanız çok geç!"]),
"lcat": (C, ["Zemin çatırdıyor! Hangisi gidecek?", "Nefesler tutuldu!", "Ayağınızın altını dinleyin!", "Bakalım kim haklı çıkacak!", "Eyvah, bir ses geldi!", "Kıpırdamayın, açıklıyorum!"]),
"ldus": (C, ["Eyvah, gittiler! Lav bugün aç!", "Cup diye lavın içine!", "Of, sıcak bir iniş oldu!", "Zemin gitti, arkadaşlar da gitti!", "Güle güle, birazdan yine bekleriz!", "Kimse sormasın, aşağısı biraz ılık!"]),
"lcok": (C, ["Toplu iniş oldu! Kulede yer açıldı!", "Bu ne kalabalık bir düşüş böyle!", "Neredeyse herkes gitti, kule bize kaldı!"]),
"lyok": (C, ["Hepiniz bildiniz! Lav bu akşam aç kaldı!", "Kimse düşmedi, helal olsun size!", "Lav boşuna ısınmış, herkes ayakta!"]),
"lkur": (C, ["Kurtulanlara kocaman bir alkış!", "Bilen kurtuldu, tırmanış sürüyor!", "Ayakta kalanlar, yukarı!", "Sağlam zemin, sağlam bilgi!"]),
"lger": (S, ["Küllerinden doğdun, hoş geldin!", "Geri geldin, lav seni istememiş!", "Pes etmek yok, işte bu!", "Üstünü silkele, devam ediyoruz!"]),
"lgel": (S, ["Düşenler üzülmesin, geri yazan kuleye döner!", "Lava düşmek bitiş değil, geri yazın, dönün!", "Düşen var mı? Geri yaz, elinden tutayım!"]),
"lkat": (S, ["Kuleye yeni biri çıktı, sıkı tutun!", "Yerin hazır, aşağı bakma yeter!", "Bir cesur daha! Kuleye hoş geldin!", "Tam zamanında çıktın, zemin sağlam. Şimdilik!"]),
"lsol": (S, ["Sol dedin, bakalım!", "Sola geçtin, zemini yokluyorum!", "Sol taraf kalabalıklaşıyor!"]),
"lsag": (S, ["Sağ dedin, bakalım!", "Sağa geçtin, hayırlısı!", "Sağ taraf kalabalıklaşıyor!"]),
"lemi": (S, ["Emin misin? O zemin bana pek sağlam gelmedi!", "Hızlı karar verdin, cesaretine hayranım!", "Yerini aldın, şimdi dua zamanı!", "Son kararın mı? Benden duymuş olma!"]),
"lmet": (C, ["Meteor katı! Gökten taş yağıyor!", "Başınızı koruyun, meteor geliyor!"]),
"lkar": (C, ["Karanlık kat! Işıkları kim kapattı?", "Göz gözü görmüyor, yalnız lav parlıyor!"]),
"lbuz": (C, ["Buz katı! Kaymayın, dikkat!", "Zemin buz tuttu, lav ise hiç üşümüyor!"]),
"lfin": (C, ["Final katı! Bu soru iki puan!", "Kulenin tepesi göründü, son soru!"]),
"lbit": (C, ["Kulenin tepesindeyiz! Bu turun kahramanları burada!", "Tırmanış bitti! Hepinize kocaman alkış!", "Tepeye ulaştık, manzara şahane!"]),
"lyen": (S, ["Birazdan yeni tırmanış var, bir yere ayrılmayın!", "Kule yeniden kuruluyor, çayları tazeleyin!"]),
"lefs": (C, ["Üst üste beş doğru! Bu bir efsane!", "Bu kişi hiç düşmüyor, ayağında yapıştırıcı mı var?", "Seri büyüyor, lav sinirden kaynıyor!"]),
"lnas": (S, ["Çok kolay: soruya bak, sol ya da sağ yaz, düşme!", "Doğru cevabın zemini durur, yanlış olan lava gider!", "Düşersen geri yaz, kuleye dönersin!"]),
"lbek": (S, ["Lav yükseliyor, ben burada terliyorum!", "Bu kulenin asansörü yok, sormayın!", "Aşağısı sıcak, sohbet daha sıcak!", "Yükseklik korkum var, belli etmiyorum!", "Mangal için güzel ateş, ama yaklaşmayın!", "Kulede çay servisi yok, ona da el atacağız!", "Hangi şehirdensiniz? Yazın, kuleden selam göndereyim!", "Doğru bileni de severim, güzel düşeni de!"]),
"lhos": (S, ["Hoş geldin, kulede yerin hazır!", "Hoş geldin, aşağı bakma yeter!", "Hoş geldin, tam zıplama vaktinde geldin!"]),
"liyi": (S, ["İyiyim, biraz terledim, lav yakın!", "Çok şükür iyiyim, ayağım yere basıyor!"]),
"lben": (S, ["Yapay zekâ sunucuyum, bu kulenin bekçisi benim!"]),
"lhed": (S, ["Lavın üstüne kar yağdı, içimiz ferahladı!", "Bir serinlik geldi, eline sağlık!", "Lav bile söndü bu incelik karşısında!"]),
"lbeg": (S, ["Beğeniler geldikçe içim serinliyor, sağ olun!", "Bir beğeni atın, şu lav biraz soğusun!"]),
"lkim": (S, ["Kimin düşeceğini ben de bilmiyorum, heyecan orada!", "Cevabı söylersem lav bana kızar!"]),
"lsiy": (S, ["Bu kulede siyaset yok, bizim derdimiz lav!"]),
"lsak": (S, ["Lava sormuşlar neden kızgınsın, içim yanıyor demiş!", "Merdiven asansöre ne demiş? Sen çıkarsın, ben basılırım!", "Kuleye niye merdiven yapmamışlar? Lav da çıkmasın diye!"]),
"lhay": (C, ["Kulede böyle bir coşku görülmedi! Devam!", "Haydi bakalım, lav duysun sesinizi!"]),
}
if __name__ == "__main__":
    T = {f"{g}{i}": [t, m] for g, (t, L) in G.items() for i, m in enumerate(L)}
    assert all(len(m) <= 90 for _, m in T.values()), [m for _, m in T.values() if len(m) > 90]
    json.dump(T, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../uzman/lav.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0); print(len(T), "söz")

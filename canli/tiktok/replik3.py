# uzman söz dağarcığını TikTok oyununa katar: şehir bilgileri, çay esprileri, hediye teşekkürleri, sohbet, hatırlama (28 Ara 2026)
import json, sys
R=json.load(open('yayin/replik.json',encoding='utf-8')); U='/home/claude/reklam-fabrikasi/canli/uzman/'; B=json.load(open(U+'bilgi.json',encoding='utf-8')); T=json.load(open('/home/claude/reklam-fabrikasi/savas/veri/turkiye.json',encoding='utf-8'))['uye']
def kat(s):
    s=s.replace('İ','i').replace('I','ı').lower()
    for a,b in zip('çğıöşüâîû','cgiosuaiu'): s=s.replace(a,b)
    return s
H=B['hamle']; TP=B['tepki']; AT={'ab3','da4','da6','da7'}      # YouTube yayınına özel sözler
def ekle(g,L):
    R['d'][g]=[k for k,_ in L]; R['m'].update(dict(L))
ekle('muhabbet',[(x['k'],x['m']) for x in H['sohbet'] if x['k'] not in('so4',)]); ekle('hediyeiste',[(x['k'],x['m']) for x in H['hediye']]); ekle('begeniiste',[(x['k'],x['m']) for x in H['begeni'] if x['k']!='be3']); ekle('hatirlat',[(x['k'],x['m']) for x in H['hatirla']]); ekle('sessiz',[(x['k'],x['m']) for x in H['davet'] if x['k'] in('da2','da3','da5')])
for g,K in (('yine',('yine1','yine2','yine3')),('gedikli',('kal1','kal2')),('kayit',('kayit',)),('sildim',('sildim',)),('tesk',tuple(f'tk{i}' for i in range(1,9))),('teso',tuple(f'to{i}' for i in range(1,6))),('tesb',('tb1','tb2','tb3')),('bilmem',('bilmem',))): ekle(g,[(k,TP[k]) for k in K])
R['soru']=[{'s':q['s'],'d':q['d'],'c':q['c']} for q in B['soru']]
for i,q in enumerate(B['soru']): R['m'][f'q{i}']=q['s']; R['m'][f'a{i}']=q['c']
for k in ('sr0','sr2','sr3','sr4','sr5'): R['m'][k]=next(x['m'] for x in H['soru'] if x['k']==k)
R['il']={}; 
for p,a in T: R['il'][kat(a)]=p; R['m']['b'+p]=B['il'][p]['b']; R['m']['y'+p]=B['il'][p]['y']
for a,p in (('gaziantep','27'),('sanliurfa','63'),('kahramanmaras','46'),('izmit','41'),('adapazari','54'),('antakya','31'),('icel','33'),('afyonkarahisar','03')): R['il'][a]=p
json.dump(R,open('yayin/replik.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':')); print(len(R['m']),'söz',len(R['il']),'il')

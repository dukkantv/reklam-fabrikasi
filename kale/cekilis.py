# gerçek çekiliş: bir kez yapılır, dosyaya yazılır, değiştirilmez
import secrets,json,os,datetime
f='cekilis-adana-urfa.json'
if not os.path.exists(f):
    S=[100,500,1000,5000,10000,50000,100000]; json.dump({'zaman':str(datetime.datetime.now()),'sonuc':[[secrets.randbelow(7),secrets.randbelow(7)] for _ in range(3)],'say':S},open(f,'w'))
j=json.load(open(f)); print(j); print([[j['say'][a] for a in x] for x in j['sonuc']])

cd /home/claude/ornek && cp arac/sehir.js uc/ && (cd uc && npx esbuild sehir.js --bundle --minify --format=esm --outfile=../yayin/sehir.js 2>&1 | grep -iE "error" ; true) && python3 -c "
h=open('arac/sehir.html',encoding='utf-8').read().replace('/*SES*/',open('arac/ses_parca.js',encoding='utf-8').read()); open('yayin/index.html','w',encoding='utf-8').write(h)"

# yayındaki sayfayı kaynaktan yeniler: bash kur2.sh <sehir-savasi klasörü> <npm klasörü>
set -e; B=$(cd "$(dirname "$0")" && pwd); t=$(mktemp -d); cp -r "$B" $t/arac; (cd $t && python3 arac/duzelt3.py); mkdir -p "$2/src"; cp $t/arac/sehir.js "$2/src/sehir.js"; (cd "$2" && npx esbuild src/sehir.js --bundle --minify --format=esm --outfile="$1/sehir.js" --log-level=warning)

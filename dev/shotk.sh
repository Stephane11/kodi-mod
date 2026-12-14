# screenshot of the running Kodi via the EventServer: bash dev/shotk.sh <name>  ->  dev/out/<name>.png (1600x900)
D="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"; mkdir -p "$D/out"; rm -f "$D/out/ks_$1.png"
python "$D/kodi_es.py" builtin "TakeScreenshot($D/out/ks_$1.png)" >/dev/null
for i in 1 2 3 4 5 6 7 8 9 10; do sleep 1; python -c "
from PIL import Image
Image.open(r'$D/out/ks_$1.png').convert('RGB').resize((1600,900)).save(r'$D/out/$1.png')" 2>/dev/null && break; done

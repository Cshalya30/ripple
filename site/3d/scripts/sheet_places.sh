#!/bin/sh
# colour every picture in a renders/valley2 folder and lay them on one sheet: sheet_places.sh <folder>
D="$(cd "$(dirname "$0")/.." && pwd -W 2>/dev/null || pwd)"; P="$D/renders/valley2/$1"; L=""; for f in "$P"/*.png; do n=$(basename "$f" .png); L="$L $n=$n"; done
mkdir -p "$P/web"; python "$D/../../design/valley/grade.py" "$P" "$P/web" $L > /dev/null
python - "$P" $(ls "$P" | grep png | sed 's/.png//') <<'P'
import sys; from PIL import Image
P, n = sys.argv[1], sys.argv[2:]; im = [Image.open(f'{P}/web/{k}.webp') for k in n]; w = 720; h = round(w * im[0].height / im[0].width); s = Image.new('RGB', (w * 2 + 8, (h + 8) * ((len(n) + 1) // 2)))
for i, m in enumerate(im): s.paste(m.resize((w, h)), ((i % 2) * (w + 8), (i // 2) * (h + 8)))
s.save(P + '/sheet.jpg'); print(n)
P

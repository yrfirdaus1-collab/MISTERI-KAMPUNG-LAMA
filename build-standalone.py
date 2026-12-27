"""Rebuild the single-file offline HTML edition, preserving all original assets."""
from pathlib import Path
import json
import re
import hashlib
here=Path(__file__).resolve().parent
html=(here/"index.html").read_text(encoding="utf-8")
pattern=r'<script>window\.NOX_ASSETS = \{\};</script>\n((?:<script src="game-assets-\d+\.js"></script>\n)+)<script>const OfflineAsset=path=>window\.NOX_ASSETS\[path\]\|\|"";</script>'
match=re.search(pattern,html)
if not match:
    raise SystemExit("Asset scripts not found.")
assets={}
for name in re.findall(r'src="([^"]+)"',match[1]):
    js=(here/name).read_text(encoding="utf-8")
    prefix="Object.assign(window.NOX_ASSETS, "
    suffix=");\n"
    assert js.startswith(prefix) and js.endswith(suffix)
    assets.update(json.loads(js[len(prefix):-len(suffix)]))
embedded='<script>\nconst OFFLINE_ASSETS='+json.dumps(assets,separators=(",",":"))+';\nconst OfflineAsset=path=>OFFLINE_ASSETS[path]||"";\n</script>'
dest=here/"NOX_PLAY_Misteri_Kampung_Lama.html"
dest.write_text(html[:match.start()]+embedded+html[match.end():],encoding="utf-8")
print("Exported",dest.name,"SHA-256:",hashlib.sha256(dest.read_bytes()).hexdigest())

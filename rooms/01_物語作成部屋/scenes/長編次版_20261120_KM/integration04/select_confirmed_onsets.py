"""Only consume room02's explicitly confirmed hashes; partial output is not a release."""
from pathlib import Path
import build,json
root=build.P/'rooms/02_イベント画像部屋/private_sources/色拡張マスク_20261120'
rows={r['tag']:r for r in build.read(build.O/'engine_smoke/delivery.json')['assets']}
for folder,pin in build.read(build.O/'confirmed_onsets.json').items():
 p=root/folder/'manifest.json';assert build.sha(p)==pin['manifest_sha256'],folder
 d=build.read(p)
 for r in d['assets']:
  if r['kind'] in ('hands','hair'):
   assert build.sha(Path(r['final']))==pin['final_sha256']
   assert build.sha(Path(r['mask']))==pin['mask_sha256']
  rows[r['tag']]=r
build.write(build.O/'engine_smoke/partial_delivery.json',json.dumps(dict(status='PARTIAL_NOT_RELEASE',confirmed=build.read(build.O/'confirmed_onsets.json'),assets=list(rows.values())),ensure_ascii=False,indent=2))

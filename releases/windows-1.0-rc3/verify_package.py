"""Check the official Windows archive, without executing or extracting anything."""
import hashlib,json,sys,zipfile
from pathlib import Path

def check(path):
    base=Path(__file__).resolve().parent
    record=json.loads((base/'verified.json').read_text(encoding='utf8'))
    with path.open('rb') as f:
        digest=hashlib.file_digest(f,'sha256').hexdigest()
    if digest!=record['sha256']:
        raise ValueError(f'ZIP SHA256 mismatch: {digest}')
    with zipfile.ZipFile(path) as z:
        if len(z.infolist())!=record['files'] or z.testzip() is not None:
            raise ValueError('archive integrity failure')
        root='kaononaiharu-1.0-rc3/'
        m=z.read(root+'build_manifest.json')
        if hashlib.sha256(m).hexdigest()!=record['manifest']:
            raise ValueError('manifest mismatch')
        hashes=json.loads(m)['game_sources']
        if set(n for n in z.namelist() if n.startswith(root+'game/'))!={root+'game/'+n for n in hashes}:
            raise ValueError('file list mismatch')
        for n,expected in hashes.items():
            if hashlib.sha256(z.read(root+'game/'+n)).hexdigest()!=expected:
                raise ValueError(n)
    print('Verified',digest,len(hashes),'game files')

if __name__=='__main__':
    check(Path(sys.argv[1]))

"""Acquire only the prospectively selected CC0 HDR files; never replace failures."""
import hashlib
import json
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
HEADERS = {'User-Agent': 'Harsh-Solar-Sensing-Research/1.0'}

def fetch(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=40).read()

if __name__ == '__main__':
    folder = ROOT / 'sources' / 'hdr'
    folder.mkdir(exist_ok=True)
    records = []
    expected = {x['id']: x for x in json.loads((ROOT/'DATA_SOURCES.json').read_text())} if (ROOT/'DATA_SOURCES.json').exists() else {}
    for scene in json.loads((ROOT / 'cohort.json').read_text())['scenes']:
        key = scene['id']
        try:
            manifest = fetch('https://api.polyhaven.com/files/' + key)
            (folder / (key + '.manifest.json')).write_bytes(manifest)
            entry = json.loads(manifest)['hdri']['1k']['hdr']
            assert entry['size'] < 32 * 1024**2
            body = fetch(entry['url'])
            assert len(body) == entry['size']
            assert hashlib.md5(body).hexdigest() == entry['md5']
            if key in expected:
                assert hashlib.sha256(body).hexdigest() == expected[key]['sha256'], 'Frozen source SHA differs'
            (folder / (key + '.hdr')).write_bytes(body)
            records.append({**scene, 'status': 'acquired', 'url': entry['url'], 'bytes': len(body), 'md5': entry['md5'], 'sha256': hashlib.sha256(body).hexdigest(), 'license': 'CC0-1.0'})
        except Exception as error:
            records.append({**scene, 'status': 'failed', 'error': repr(error)})
        (ROOT / 'sources' / 'hdr-acquisition.json').write_text(json.dumps(records, indent=2) + '\n')
        print(key, records[-1]['status'], flush=True)
    assert len(records) == 16 and all(x['status'] == 'acquired' for x in records)

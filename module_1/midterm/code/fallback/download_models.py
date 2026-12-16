"""Download upstream model assets and record the exact bytes used locally."""
import bz2
import hashlib
import json
from pathlib import Path
import shutil
import urllib.request

ROOT = Path(__file__).resolve().parent
MODELS = ROOT / 'models'
SOURCES = {
    'deploy.prototxt': 'https://raw.githubusercontent.com/opencv/opencv/4.x/samples/dnn/face_detector/deploy.prototxt',
    'res10_300x300_ssd_iter_140000.caffemodel': 'https://raw.githubusercontent.com/opencv/opencv_3rdparty/dnn_samples_face_detector_20170830/res10_300x300_ssd_iter_140000.caffemodel',
    'shape_predictor_68_face_landmarks.dat.bz2': 'https://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2',
}

def sha256(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()

def main():
    MODELS.mkdir(exist_ok=True)
    rows = []
    for name, source in SOURCES.items():
        target = MODELS / name
        if not target.exists():
            temp = target.with_suffix(target.suffix + '.partial')
            print('Downloading', name, flush=True)
            request = urllib.request.Request(source, headers={'User-Agent': 'SG1-academic-reproducibility/1.0'})
            with urllib.request.urlopen(request, timeout=120) as response, temp.open('wb') as f:
                shutil.copyfileobj(response, f, length=1024 * 1024)
            temp.replace(target)
        rows.append({'file': name, 'source': source, 'bytes': target.stat().st_size, 'sha256': sha256(target)})
        print(name, target.stat().st_size, rows[-1]['sha256'], flush=True)
    archive = MODELS / 'shape_predictor_68_face_landmarks.dat.bz2'
    predictor = MODELS / 'shape_predictor_68_face_landmarks.dat'
    if not predictor.exists():
        with bz2.open(archive, 'rb') as source, predictor.open('wb') as target:
            shutil.copyfileobj(source, target, length=1024 * 1024)
    rows.append({'file': predictor.name, 'source': 'decompressed from the above upstream .bz2', 'bytes': predictor.stat().st_size, 'sha256': sha256(predictor)})
    (MODELS / 'manifest.json').write_text(json.dumps(rows, indent=2), encoding='utf-8')
    print('Model manifest saved.', flush=True)

if __name__ == '__main__':
    main()

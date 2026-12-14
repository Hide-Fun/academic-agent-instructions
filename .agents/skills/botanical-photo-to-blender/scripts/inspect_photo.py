#!/usr/bin/env python3
"""Write an orientation-correct preview and native-resolution crops; never edit input."""
import argparse
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageOps


def inspect_photo(source, output_dir, crops=(), max_side=1600, replace=False):
    source = Path(source).resolve()
    output = Path(output_dir).resolve()
    if max_side < 1:
        raise ValueError('max_side must be positive')
    with Image.open(source) as raw:
        raw_size = raw.size
        im = ImageOps.exif_transpose(raw)
        im.load()
    boxes = [tuple(map(int, box)) for box in crops]
    for box in boxes:
        if len(box) != 4 or not (0 <= box[0] < box[2] <= im.width and
                                 0 <= box[1] < box[3] <= im.height):
            raise ValueError(f'Crop outside oriented image {im.size}: {box}')
    stem = source.stem
    names = [f'{stem}-preview.png', f'{stem}-inspection.json']
    names += [f'{stem}-crop-{i:02d}.png' for i in range(1, len(boxes) + 1)]
    destinations = [output / n for n in names]
    for dest in destinations:
        if dest.resolve() == source:
            raise ValueError('Output would overwrite the source image')
        if dest.is_symlink():
            raise ValueError(f'Refusing symlink output: {dest}')
        if dest.exists() and not replace:
            raise FileExistsError(f'Output already exists: {dest}')
    digest = hashlib.sha256()
    with source.open('rb') as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(block)
    output.mkdir(parents=True, exist_ok=True)
    # An ordinary resampling preview is separate from evidence-preserving crops.
    if im.mode not in ('RGB', 'RGBA', 'L', 'LA'):
        im = im.convert('RGB')
    preview = im.copy()
    preview.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
    preview.save(destinations[0])
    entries = []
    for i, box in enumerate(boxes, 1):
        target = output / f'{stem}-crop-{i:02d}.png'
        crop = im.crop(box)
        crop.save(target)
        entries.append({'file': target.name, 'box_ltrb': box, 'size': crop.size,
                        'resampled': False})
    report = {'source': str(source), 'source_sha256': digest.hexdigest(),
              'raw_size': raw_size, 'oriented_size': im.size,
              'coordinate_system': 'EXIF-transposed image; right/bottom exclusive',
              'preview': {'file': destinations[0].name, 'size': preview.size},
              'crops': entries}
    destinations[1].write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source')
    p.add_argument('--output-dir', required=True)
    p.add_argument('--crop', nargs=4, type=int, action='append', default=[])
    p.add_argument('--max-side', type=int, default=1600)
    p.add_argument('--replace', action='store_true', help='Replace existing generated outputs')
    a = p.parse_args()
    try:
        report = inspect_photo(a.source, a.output_dir, a.crop, a.max_side, a.replace)
    except (OSError, ValueError) as exc:
        p.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()

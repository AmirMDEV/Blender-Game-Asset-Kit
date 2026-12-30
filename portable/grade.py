"""Prepare an anonymous image review and check a separate reviewer's scorecard."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import struct
import sys
import zlib


VIEWS = ('Hero', 'Front', 'Reverse')
PROOF = (*VIEWS, 'Detail', 'Clay')
GAME = tuple(f'{part}-{view}' for part in ('Master', 'LOD0', 'LOD1', 'LOD2')
             for view in VIEWS)
GUIDE = Path(__file__).with_name('GRADE.md')


def rubric(clean, game):
    rules = dict(identity=['Hero', 'Baseline', 'Unrelated'], function=['Front'],
                 assembly=['Reverse', 'Clay'], legibility=['Detail'], wear=['Hero'])
    if clean:
        rules['wear'].append('Clean')
    if game:
        rules['game'] = ['LOD0', 'LOD1', 'LOD2']
    return rules


def digest(data):
    return sha256(data).hexdigest()


def png(data):
    """Remove Blender text, path and time metadata without re-encoding pixels."""
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('expected PNG')
    out, pos, pixels = bytearray(data[:8]), 8, bytearray()
    while pos + 12 <= len(data):
        size, kind = struct.unpack_from('>I4s', data, pos)
        end = pos + size + 12
        body = data[pos+8:end-4]
        if end > len(data) or zlib.crc32(kind + body) != int.from_bytes(data[end-4:end], 'big'):
            raise ValueError('damaged PNG chunk')
        if pos == 8 and (kind != b'IHDR' or size != 13 or not all(struct.unpack('>II', body[:8]))):
            raise ValueError('invalid PNG header')
        if kind in (b'IHDR', b'PLTE', b'IDAT', b'IEND', b'tRNS', b'sRGB', b'gAMA', b'cHRM'):
            out.extend(data[pos:end])
        if kind == b'IDAT':
            pixels.extend(body)
        if kind == b'IEND' and not size and end == len(data) and pixels:
            if zlib.decompress(pixels):
                return bytes(out)
        pos = end
    raise ValueError('incomplete PNG')


def person(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('maker and reviewer IDs are required')
    return ''.join(value.split()).casefold()


def write(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')


def prepare(pack, proof, baseline, unrelated, maker, clean=None, game=None):
    person(maker)
    paths = {name: proof / f'Master-{name}.png' for name in PROOF}
    paths.update(Baseline=baseline, Unrelated=unrelated)
    if clean:
        paths['Clean'] = clean
    if game:
        paths.update({key: game / f'{key}.png' for key in GAME})
    manifest = dict(maker=maker, guide=digest(GUIDE.read_bytes()), images={})
    copies = {}
    for label, path in paths.items():
        data = path.read_bytes()
        image = png(data)
        if label not in GAME and image in copies.values():
            raise ValueError(f'{label} repeats another review image')
        copies[label] = image
        manifest['images'][label] = dict(source=str(path.resolve()), raw=digest(data), image=digest(image))
    pack.mkdir(parents=True, exist_ok=False)
    review = pack / 'Review'
    review.mkdir()
    for label, image in copies.items():
        (review / f'{label}.png').write_bytes(image)
    (review / GUIDE.name).write_bytes(GUIDE.read_bytes())
    write(pack / 'manifest.json', manifest)
    scores = {key: dict(score=None, observation='', blocker='') for key in rubric(clean, game)}
    write(review / 'card.json', dict(pack=digest((pack / 'manifest.json').read_bytes()),
                                     reviewer='', criteria=scores))
    return review


def check(pack, require_game=False):
    review = pack / 'Review'
    raw = (pack / 'manifest.json').read_bytes()
    manifest = json.loads(raw)
    card = json.loads((review / 'card.json').read_text(encoding='utf-8-sig'))
    if set(card) != {'pack', 'reviewer', 'criteria'} or card['pack'] != digest(raw):
        raise ValueError('wrong pack or modified manifest')
    if person(manifest['maker']) == person(card['reviewer']):
        raise ValueError('maker cannot review their own work')
    if digest((review / GUIDE.name).read_bytes()) != manifest['guide'] or digest(GUIDE.read_bytes()) != manifest['guide']:
        raise ValueError('rubric changed')
    images = manifest['images']
    game = any(name in images for name in GAME)
    clean = 'Clean' in images
    if require_game and not game:
        raise ValueError('game review required')
    expected = {*PROOF, 'Baseline', 'Unrelated'}
    if clean:
        expected.add('Clean')
    if game:
        expected.update(GAME)
    if set(images) != expected:
        raise ValueError('incomplete or unexpected view set')
    for label, record in images.items():
        if digest(Path(record['source']).read_bytes()) != record['raw']:
            raise ValueError(f'stale source {label}')
        if digest((review / f'{label}.png').read_bytes()) != record['image']:
            raise ValueError(f'changed image {label}')
    rules = rubric(clean, game)
    if set(card['criteria']) != set(rules):
        raise ValueError('incorrect criteria')
    scores, notes = {}, set()
    for key, labels in rules.items():
        row = card['criteria'][key]
        if set(row) != {'score', 'observation', 'blocker'}:
            raise ValueError(f'{key} needs a score, observation and blocker field')
        score, note, blocker = row['score'], row['observation'], row['blocker']
        if type(score) is not int or not 0 <= score <= 4 or not isinstance(blocker, str):
            raise ValueError(f'{key} requires integer 0–4 and text blocker')
        if score < 3 or blocker.strip():
            raise ValueError(f'{key} failed ({score}/4) {blocker}')
        if not isinstance(note, str):
            raise ValueError(f'invalid {key} observation')
        note = ' '.join(note.casefold().split())
        if len(note) < 25 or note in notes or any(not re.search(rf'\b{label}\b', note, re.I) for label in labels):
            raise ValueError(f'{key} needs a unique observation of 25+ characters citing {", ".join(labels)}')
        notes.add(note)
        scores[key] = score
    return scores


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    start = commands.add_parser('prepare')
    start.add_argument('pack', type=Path)
    for name in ('proof', 'baseline', 'unrelated', 'clean', 'game'):
        start.add_argument('--' + name, type=Path, required=name not in ('clean', 'game'))
    start.add_argument('--maker', required=True)
    finish = commands.add_parser('check')
    finish.add_argument('pack', type=Path)
    finish.add_argument('--require-game', action='store_true')
    args = vars(parser.parse_args())
    action = args.pop('action')
    try:
        if action == 'prepare':
            print('Give only this folder to the reviewer', prepare(**args))
        else:
            print('Accepted reviewer scorecard', json.dumps(check(**args)))
    except (OSError, ValueError, TypeError, KeyError, zlib.error) as error:
        print('Review rejected -', error, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())

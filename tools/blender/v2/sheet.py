# Lays out a unit's preview pictures (run by kit.py with the system Python, which has Pillow).
import json, sys
from PIL import Image

BG = (90, 95, 105)
job = json.load(open(sys.argv[1]))

def row(paths):
    ims = [Image.open(p).convert('RGBA') for p in paths]
    w = sum(i.width for i in ims); h = max(i.height for i in ims)
    out = Image.new('RGBA', (w, h), BG + (255,)); x = 0
    for i in ims: out.paste(i, (x, 0), i); x += i.width
    return out

def stack(ims):
    w = max(i.width for i in ims); h = sum(i.height for i in ims)
    out = Image.new('RGBA', (w, h), BG + (255,)); y = 0
    for i in ims: out.paste(i, (0, y), i); y += i.height
    return out

# a building has no walk, attack or death rows: its strip is the battle-camera view
strips = stack([row(r) for r in job['rows']]) if job['rows'] else Image.open(job['game']).convert('RGBA')
strips.convert('RGB').save(job['strips'], quality=85)
hero = Image.open(job['hero']).convert('RGBA'); th = Image.new('RGBA', hero.size, BG + (255,)); th.paste(hero, (0, 0), hero)
th.convert('RGB').resize((hero.width // 2, hero.height // 2), Image.LANCZOS).save(job['thumb'], quality=85)
top = row(job['turn'] + [job['game']])
review = stack([top, strips])
review.convert('RGB').save(job['review'])

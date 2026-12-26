#!/usr/bin/env python3
"""Smaller WebP copies of the photographs, for small screens and small frames.

Run after adding or replacing photographs:  python3 tools/variants.py
Needs Pillow. The originals are never touched: the full-screen viewer keeps using them.
Writes s/<width>/<same path>.webp and skips what is already up to date.
"""
import os, sys
from concurrent.futures import ProcessPoolExecutor
from glob import glob
from PIL import Image

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
JOBS = [  # width, quality, files
    (640, 82, 'p/*/*.jpg'),   # photographs in the grid of a book
    (960, 84, 'c/*.jpg'),     # covers
    (640, 86, 'd/*.jpg'), (960, 86, 'd/*.jpg'),          # drawings
    (960, 84, 'l/[345].jpg'), (960, 84, 'n/[acs]*.jpg'),  # landscapes that open the folders
    (400, 78, 'ex-small.jpg'),  # the bookplate on the first screen
]

def make(job):
    width, quality, src = job
    out = f's/{width}/{os.path.splitext(src)[0]}.webp'
    if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(src):
        return 0
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im = Image.open(src).convert('RGB')
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(out, quality=quality, method=5)
    return 1

if __name__ == '__main__':
    jobs = [(w, q, f) for w, q, g in JOBS for f in sorted(glob(g))]
    with ProcessPoolExecutor() as ex:
        print(sum(ex.map(make, jobs, chunksize=8)), 'written of', len(jobs))

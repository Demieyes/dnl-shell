"""Ribbit Ronin: the pictures the raw takes leave out (they move on twos and jump between poses), made on this computer with RIFE 4.6 (MIT, ncnn build;
free, no credits). Every picture asked for is kept in <frames folder>/mid/, cut out by frog_key.py like the takes' own. Used by make_films.py.
    RIFE=<folder with rife_ncnn_vulkan_python and its models/rife-v4.6>"""
import os, sys, tempfile
import numpy as np
from PIL import Image
sys.path.insert(0, os.environ.get('RIFE', '/home/claude/rife')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_r = None
def rife():
    global _r
    if _r is None:
        from rife_ncnn_vulkan_python import Rife
        _r = Rife(gpuid=-1, model='rife-v4.6', num_threads=2)
    return _r
def wall(im):
    """on the takes' flat magenta, widened to a multiple of 32 (the processor build shears other widths)"""
    b = Image.new('RGBA', (768, 1280), (255, 0, 255, 255)); b.alpha_composite(im, (24, 0)); return b.convert('RGB')
def between(src, a, b, t):
    """picture `t` of the way from a to b, each (folder, number)"""
    import frog_key
    name = f'{src}/mid/{a[0]}{a[1]:03d}-{b[0]}{b[1]:03d}-{round(t * 100):02d}.png'
    if not os.path.exists(name):
        os.makedirs(f'{src}/mid', exist_ok=True); A, B = (wall(Image.open(f'{src}/{f}/{i:03d}.png').convert('RGBA')) for f, i in (a, b))
        with tempfile.NamedTemporaryFile(suffix='.png') as f: rife().process(A, B, timestep=t).crop((24, 0, 744, 1280)).save(f.name); frog_key.cut(f.name).save(name)
    return name

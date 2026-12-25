"""python3 blender/materials/build.py [names...]   builds the tiling sets (all when no names are given)."""
import os, sys, time, traceback
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sets_built, sets_ground, sets_surface, extras   # noqa: F401  (they register themselves)
from registry import SETS
from tex import DST, Image


def run(n):
    t = time.time()
    try: SETS[n]()
    except Exception: traceback.print_exc()
    print(f'   {n} {time.time() - t:.1f}s', flush=True)


def full(n):
    p = next((q for q in (f'{DST}/{n}_a.webp', f'{DST}/{n}.webp') if os.path.exists(q)), None); return bool(p) and (Image.open(p).width >= 1024 or n in ('water_n', 'noise_rgba'))


if __name__ == '__main__':
    names = sys.argv[1:] or sorted(SETS, key=full)   # missing and draft-size ones first
    with Pool(min(2, len(names)), maxtasksperchild=4) as p: p.map(run, names, chunksize=1)

"""Every enemy there is a model of: the first eighteen in enemies.py, the rest in maps/, one file for each town.

ENEMIES: id -> (builder, cell px, world units that match the enemy's size in enemies.json, has an attack animation)
MAPS: town -> the ids modelled in its file"""
import glob
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from enemies import ENEMIES as FIRST  # noqa: E402

ENEMIES = dict(FIRST)
MAPS = {}
for path in sorted(glob.glob(os.path.join(HERE, 'maps', '*.py'))):
    name = os.path.splitext(os.path.basename(path))[0]
    if name.startswith('_'):
        continue
    found = importlib.import_module(f'maps.{name}').ENEMIES
    twice = set(found) & set(ENEMIES)
    if twice:
        raise ValueError(f'maps/{name}.py models enemies that are there already: {sorted(twice)}')
    ENEMIES.update(found)
    MAPS[name] = list(found)

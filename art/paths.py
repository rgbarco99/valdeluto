"""paths.py - Where the art scripts read and write. Run them from inside art/."""
import os
ART = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(os.path.dirname(ART), 'assets', '')
MAKEHUMAN = os.path.join(os.environ.get('MAKEHUMAN', os.path.join(ART, 'makehuman')), 'data', '')   # folder "makehuman" of the MakeHuman source
for s in ('exr', 'png'): os.makedirs(os.path.join(ART, s), exist_ok=True)

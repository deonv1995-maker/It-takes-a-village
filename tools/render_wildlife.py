"""Render original wildlife using the shared native preview pipeline."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from animal_preview import render_pack,ROOT
requested=set(sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else set()
render_pack(ROOT/'art/wildlife',['red-deer-stag','red-deer-doe','grey-wolf','wild-boar','red-fox','badger','brown-hare','european-rabbit'],requested)

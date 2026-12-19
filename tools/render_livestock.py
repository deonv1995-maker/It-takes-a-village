"""Verify both LODs in Blender and render the authored livestock assets."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from animal_preview import render_pack,ROOT
requested=set(sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else set()
render_pack(ROOT/'art/livestock',['horse','bull','cow','donkey','pig-boar','pig-sow','ram','ewe','goat','rooster','hen'],requested,(1800,620))

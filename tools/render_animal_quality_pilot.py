"""Render matched orthographic previews of the original anatomy pilot."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from animal_preview import render_pack, ROOT
render_pack(ROOT/'art/animal-pilot',['chestnut-horse'],{'chestnut-horse'})

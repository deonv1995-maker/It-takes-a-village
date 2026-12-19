"""Wildlife asset contract regression check."""
import sys
from pathlib import Path
from test_animal_pack import check_pack
if __name__=='__main__':check_pack('wildlife',Path(sys.argv[1] if len(sys.argv)>1 else 'dist'))

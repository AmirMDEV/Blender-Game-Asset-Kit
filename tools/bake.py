from pathlib import Path
import sys
from transfer import bake
if __name__=='__main__':
    bake(Path(sys.argv[1]).resolve(),int(sys.argv[2]))

#!/usr/bin/env python3
import runpy
from pathlib import Path
if __name__ == '__main__':
    runpy.run_path(str(Path(__file__).resolve().parent / 'scripts' / 'export_artwork.py'), run_name='__main__')

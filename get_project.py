from pathlib import Path
from typing import Protocol
import os 

import argparse
parser = argparse.ArgumentParser(description='For check project')
parser.add_argument('input', type=str, help='Input Dir')
args = parser.parse_args()

class Writable(Protocol):
    def write(s: str) -> None: ...

PASS_WORD = ["venv"]
SUPPORT_TYPE = [".py", '.js', '.html']

def get(path: str | Path, write: Writable):
    path = Path(path)
    
    for element in os.listdir(path):
        element = path / element
        
        if element.is_dir():
            next_path = element
            if next_path.name in PASS_WORD:
                continue
            
            get(next_path, write)
        
        elif element.suffix in SUPPORT_TYPE:
            with open(element, 'r', encoding='utf-8') as f:
                write.write(f.read())

with open("project.txt", 'w', encoding='utf-8') as F:
    get(args.input, F)
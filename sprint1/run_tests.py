import os
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
cmd = [str(Path('E:/bluestocks2/.venv/Scripts/python.exe').resolve()), '-m', 'pytest', '-q', 'tests/etl']
result = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
print(result.stdout)
print(result.stderr)
print(f'EXIT_CODE={result.returncode}')

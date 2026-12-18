"""Launch PsyBot using an isolated uv environment."""
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def main():
    uv = shutil.which('uv')
    if not uv:
        print('Install uv before launching PsyBot.', file=sys.stderr)
        return 1
    return subprocess.call([uv, 'run', '--no-dev', 'python', '-m', 'psybot', *sys.argv[1:]], cwd=ROOT)


if __name__ == '__main__':
    raise SystemExit(main())

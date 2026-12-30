"""Install the four project skills and their local tools without changing user settings."""
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run(*args):
    subprocess.run(list(map(str, args)), cwd=ROOT, check=True,
                   creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))


def install():
    npm = shutil.which('npm.cmd' if os.name == 'nt' else 'npm')
    if not npm or sys.version_info < (3, 11):
        raise SystemExit('Install Python 3.14 and Node.js 24 first. See GUIDE.md.')
    env = ROOT / '.venv'
    python = env / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
    if env.is_symlink() or (env.exists() and not (env / 'pyvenv.cfg').is_file()):
        raise SystemExit('Use a fresh kit folder. The existing .venv is not a local environment.')
    if not python.exists():
        run(sys.executable, '-m', 'venv', env)
    run(python, '-m', 'pip', 'install', '-r', 'requirements.txt')
    if not (ROOT / 'node_modules').exists():
        run(npm, 'ci', '--ignore-scripts', '--no-audit', '--no-fund')
    os.environ['RELAY_DEPS'] = str(ROOT)
    if not os.environ.get('RELAY_BROWSER') and not shutil.which('chromium'):
        run(python, '-m', 'playwright', 'install', 'chromium')
    run(python, 'playbook.py', 'check')
    run(python, 'kit.py', 'doctor')
    print('Open this folder in your agent. Ask it to read START.md and name a prop.')


if __name__ == '__main__':
    try:
        install()
    except subprocess.CalledProcessError as exc:
        sys.exit(exc.returncode)

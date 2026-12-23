"""Switch the profile theme by copying themes/<name>/README.md to the root README.md.

Each theme keeps its own README in themes/<name>/ and its own images in assets/<name>/; the daily workflow
regenerates the images for every theme, so any theme can be switched on with fresh data.

Usage:
  python scripts/use_theme.py            # re-sync README.md from the theme named in themes/ACTIVE
  python scripts/use_theme.py beasts     # switch to a theme (and remember it in themes/ACTIVE)
  python scripts/use_theme.py --list     # show the available themes
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
THEMES = ROOT / 'themes'
available = sorted(p.name for p in THEMES.iterdir() if (p / 'README.md').is_file())
active = (THEMES / 'ACTIVE').read_text(encoding='utf-8').strip()

if len(sys.argv) > 1 and sys.argv[1] == '--list':
    for name in available:
        print(('* ' if name == active else '  ') + name)
    raise SystemExit

name = sys.argv[1] if len(sys.argv) > 1 else active
if name not in available:
    raise SystemExit(f'unknown theme {name!r}; available: {", ".join(available)}')

(THEMES / 'ACTIVE').write_text(name + '\n', encoding='utf-8')
body = (THEMES / name / 'README.md').read_text(encoding='utf-8')
note = f'<!-- Theme: {name}. Generated from themes/{name}/README.md by scripts/use_theme.py; edit that file instead. -->\n'
(ROOT / 'README.md').write_text(note + body, encoding='utf-8')
print(f'README.md <- themes/{name}/README.md')

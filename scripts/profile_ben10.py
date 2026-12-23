"""Generate / update Ben 10 themed SVG assets with live GitHub data + user config."""
import re
from collections import Counter
from pathlib import Path

import yaml

from profile_data import load

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'assets' / 'ben10'
CONFIG = ROOT / 'themes' / 'ben10' / 'config.yml'

LEVEL_COLORS = {
    'NONE':           '#0d1a0d',
    'FIRST_QUARTILE': '#003300',
    'SECOND_QUARTILE': '#006600',
    'THIRD_QUARTILE': '#00AA00',
    'FOURTH_QUARTILE': '#00FF00',
}


def _load_config():
    with open(CONFIG, encoding='utf-8') as f:
        return yaml.safe_load(f)


def _lang_stats(repos):
    counter = Counter()
    for r in repos:
        lang = (r.get('primaryLanguage') or {}).get('name')
        if lang:
            counter[lang] += 1
    total = sum(counter.values()) or 1
    result = []
    for lang, count in counter.most_common(4):
        pct = round(count / total * 100)
        result.append((lang, pct))
    leftovers = 100 - sum(p for _, p in result)
    if leftovers > 0 and len(result) >= 4:
        result[-1] = ('Other', result[-1][1] + leftovers)
    elif leftovers > 0:
        result.append(('Other', leftovers))
    return result


def update_profile(d, cfg):
    path = ASSETS / 'profile.svg'
    svg = path.read_text(encoding='utf-8')
    p = cfg.get('profile', {})

    svg = re.sub(r'(class="title"[^>]*>)[^<]+', rf'\g<1>{p["name"]}', svg)
    svg = re.sub(r'(class="sub"[^>]*>)[^<]+', rf'\g<1>{p["tagline"]}', svg)

    tag_lines = svg.split('\n')
    new_lines = []
    tag_idx = 0
    tag_values = [
        p['clearance'].replace('REPOSITORIES: ', f'REPOSITORIES: {d.repo_count} · ').rstrip(' ·'),
        f'REPOSITORIES: {d.repo_count} · {p["specialization_prefix"]}',
    ]
    clearance_line = f'{p["clearance"]}'
    spec_line = f'REPOSITORIES: {d.repo_count} · {p["specialization_prefix"]}'

    svg = re.sub(r'(y="175">)[^<]+', rf'\1{clearance_line}', svg)
    svg = re.sub(r'(y="195">)[^<]+', rf'\1{spec_line}', svg)
    svg = re.sub(r'(y="230">)[^<]+', rf'\g<1>{p["bottom_text"]}', svg)
    svg = re.sub(r'>OMNITRIX DATABASE<', f'>{p["header_1"]}<', svg)
    svg = re.sub(r'>PLUMBER AGENT FILE<', f'>{p["header_2"]}<', svg)

    path.write_text(svg, encoding='utf-8')
    print(f'  profile.svg  name={p["name"]} repos={d.repo_count}')


def update_stats(d, cfg):
    path = ASSETS / 'stats.svg'
    svg = path.read_text(encoding='utf-8')

    langs = _lang_stats(d.repos)
    primary_lang = langs[0][0] if langs else 'Python'
    hq = cfg.get('stats', {}).get('hq_base', 'IMTC')

    svg = re.sub(r'(>)\d+(</text>\s*</g>\s*<g transform="translate\(210,55\)")', rf'\g<1>{d.repo_count}\2', svg)
    svg = re.sub(r'(STAR ENERGY</text>\s*<text[^>]*>)\d+', rf'\g<1>{d.stars}', svg)
    svg = re.sub(r'(PRIMARY DNA</text>\s*<text[^>]*>)\w+', rf'\g<1>{primary_lang}', svg)
    svg = re.sub(r'(HQ BASE</text>\s*<text[^>]*>)\w+', rf'\g<1>{hq}', svg)

    lines = svg.split('\n')
    new_lines = []
    lang_idx = 0
    bar_pattern = re.compile(r'fill="#(?:00FF00|00AA00|006600|004400)" opacity="0\.7"/>')
    label_pattern = re.compile(r'fill="#e0e0e0;" x="210"')
    bar_colors = ['#00FF00', '#00AA00', '#006600', '#004400']
    for line in lines:
        if lang_idx < len(langs):
            if bar_pattern.search(line):
                bar_width = int(langs[lang_idx][1] / 100 * 200)
                line = re.sub(
                    r'width="\d+" height="10" rx="3" fill="#(?:00FF00|00AA00|006600|004400)"',
                    f'width="{bar_width}" height="10" rx="3" fill="{bar_colors[lang_idx]}"',
                    line,
                )
            if label_pattern.search(line):
                lang_name, lang_pct = langs[lang_idx]
                line = re.sub(r'>[^<]*\d+%<', f'>{lang_name} {lang_pct}%<', line)
                lang_idx += 1
        new_lines.append(line)
    svg = '\n'.join(new_lines)

    path.write_text(svg, encoding='utf-8')
    print(f'  stats.svg  repos={d.repo_count} stars={d.stars} lang={primary_lang} hq={hq}')


def update_contrib(d):
    path = ASSETS / 'contrib.svg'
    weeks = d.weeks[-52:]

    cells = []
    x_start = 30
    for wi, week in enumerate(weeks):
        for di, day in enumerate(week['contributionDays']):
            x = x_start + wi * 14
            y = 60 + di * 14
            color = LEVEL_COLORS.get(day.get('contributionLevel', 'NONE'), '#0d1a0d')
            cells.append(f'    <rect x="{x}" y="{y}" width="11" height="11" rx="2" fill="{color}"/>')

    svg = path.read_text(encoding='utf-8')
    svg = re.sub(
        r'Contribution timeline · \d+ repos',
        f'Contribution timeline · {d.repo_count} repos',
        svg,
    )
    svg = re.sub(
        r'(y="44"[^/]*/>\s*)((?:\s*<rect x="\d+" y="\d+" width="11".*?/>)+)',
        r'\1' + '\n' + '\n'.join(cells),
        svg,
        flags=re.DOTALL,
    )
    path.write_text(svg, encoding='utf-8')
    print(f'  contrib.svg  weeks={len(weeks)}')


def update_readme_alt(d):
    langs = _lang_stats(d.repos)
    primary_lang = langs[0][0] if langs else 'Python'
    readme = ROOT / 'themes' / 'ben10' / 'README.md'
    text = readme.read_text(encoding='utf-8')
    text = re.sub(
        r'alt="\d+ repos · \d+ stars · \w+ primary',
        f'alt="{d.repo_count} repos · {d.stars} stars · {primary_lang} primary',
        text,
    )
    text = re.sub(
        r'alt="Bellwood Activity Monitor · \d+ repos',
        f'alt="Bellwood Activity Monitor · {d.repo_count} repos',
        text,
    )
    readme.write_text(text, encoding='utf-8')


def main():
    print('Ben 10 theme: fetching data...')
    d = load()
    cfg = _load_config()
    print(f'  repos={d.repo_count} stars={d.stars}')
    update_profile(d, cfg)
    update_stats(d, cfg)
    update_contrib(d)
    update_readme_alt(d)
    print('Done.')


if __name__ == '__main__':
    main()

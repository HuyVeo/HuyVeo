# Profile themes

Each theme is a complete profile README with its own images. The theme named in `ACTIVE` is the one shown on the profile.
The daily workflow regenerates the images for every theme, so switching always shows fresh data.

| Theme | Folder | Images | Generator |
| --- | --- | --- | --- |
| Naruto — HuyVeo in Konoha, Vietnamese | `themes/naruto` | `assets/naruto/` | `profile_naruto.py` and `naruto_*.py` |
| Ben 10 — Omnitrix wielder, Vietnamese | `themes/ben10` | `assets/ben10/` | `profile_ben10.py` and `ben10_*.py` |

## Switch theme

```sh
python scripts/use_theme.py --list     # * marks the active theme
python scripts/use_theme.py ben10      # switch, then commit README.md and themes/ACTIVE
```

Edit a theme in `themes/<name>/README.md`, not the root `README.md`; the root file is regenerated from the active theme.

## HuyVeo in Konoha

Run `python scripts/profile_naruto.py` with `GITHUB_TOKEN` set, then `python scripts/use_theme.py naruto`.
The Naruto template and its five project links are generated together, so make content changes in `scripts/profile_naruto.py`.

- Each house represents a week. Windows run Sunday–Saturday and use GitHub's contribution levels.
- Rank milestones: 100 (Genin), 500 (Chūnin), 1,500 (Jōnin), 3,000 (ANBU), 5,000 (Sannin), 10,000 (Hokage).
- Longest streak unlocks Sharingan (7d), Mangekyō (30d), Rinnegan (100d).
- Six techniques and four AI partners are curated in `scripts/naruto_scrolls.py`.

## Add a theme

1. `themes/<name>/README.md` with images under `assets/<name>/`.
2. A generator script in `scripts/`, plus a step for it in `.github/workflows/decorations.yml`.
3. A row in the table above.

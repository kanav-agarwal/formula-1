# Working on this game in a new session

The published game is `index.html` (built). Everything needed to change it is in `src/`.

## Set up (once per session)
```bash
mkdir -p /home/claude && cd /home/claude
git clone https://github.com/kanav-agarwal/formula-1   # (or use the session's clone)
cp -r formula-1/src/* /home/claude/
mkdir -p trk && cp formula-1/src/tools/* trk/ && cp formula-1/src/tests/* /home/claude/
mkdir -p vend fnt && (cd vend && npm pack three@0.128.0 && tar xzf three-0.128.0.tgz) && (cd fnt && npm pack @fontsource/titillium-web@5.3.0 && tar xzf fontsource-titillium-web-5.3.0.tgz)
pip install --break-system-packages shapely playwright
python3 build.py        # writes dist/index.html, dist/artifact.html, dist/sw.js, manifest, icons
```
Paths in the scripts assume `/home/claude`.

Also restore the cached elevation so it isn't downloaded again: `mkdir -p /home/claude/osm && cp formula-1/src/cache/*.elev.json /home/claude/osm/`.

## Files
- `vegas-f1.html`: the game source (three.js r128). `build.py` inlines three.js, post-processing, fonts, textures, `tracks.js` and `envdata.js` into one file.
- `tracks.js`: every circuit: outline (metres, x east, y north from origin `o` = [lon, lat]), official start line, official corners `tn` = [[lap fraction, label]], length, laps, type.
- `envdata.js`: real surroundings per circuit (`window.F1ENV`), currently empty `{}`.
- `tools/fetch_env.py`: downloads each circuit's surroundings from OpenStreetMap (overpass-api.de) and elevation (api.opentopodata.org); writes `/home/claude/env/<id>.json`. `tools/pack_env.py` bundles them into `envdata.js`. The renderer for this data is already in the game (search "real surroundings from OpenStreetMap").
- `tools/conv.py`, `prep.js`, `fitturns.js`: how `tracks.js` was made (only needed to rebuild it).
- `tests/`: Playwright checks. `python3 mkdbg.py` makes `dbg3.html` with test hooks; `tall.py` loads and drives every circuit; `tview.py id:tod:seconds` takes screenshots.

## Next job: real surroundings for every circuit
Status (2026-12-10): elevation for all 23 circuits is downloaded and saved in `src/cache/`. OpenStreetMap is NOT downloaded yet: overpass-api.de dropped every connection for 50+ minutes, and the mirror overpass.kumi.systems was not yet allowed in that session's network settings.

`fetch_env.py` changes: `python3 fetch_env.py --elev` fetches elevation only; set `OVP=https://overpass.kumi.systems/api/interpreter` to use a mirror; elevation spikes/voids are removed (despike: only points above or below ALL neighbours by >20 m, so real hills such as Monaco and Spielberg are kept); grid points inside water are flattened to shoreline height.
`tests/taer.py id[,id]` takes aerial screenshots (overview + 3 low views, HUD hidden) into `/home/claude/shots/a_<id>_<n>.png`; it needs `mkdbg.py` (now exposes the camera hook `window.__AER`).

1. `cd /home/claude/trk && python3 fetch_env.py` (all circuits except Las Vegas; ~15 min; raw downloads cached in /home/claude/osm/).
2. `python3 pack_env.py && cd .. && python3 build.py`.
3. Check sizes (envdata.js may be several MB; if too big, load per-circuit files for the GitHub build and keep the artifact single-file).
4. Screenshot every circuit (`tests/tview.py`) and compare with what each place really looks like; fix buildings on the track, water levels, tree density, pit-lane clashes.
5. Optionally extend to Las Vegas (its scenery is hand-made; the Sphere uses real coordinates).
6. Deploy: copy `dist/index.html` and `dist/sw.js` to this repo's root (and `flappy-bird/vegas-f1/` if still used), commit, push; republish the artifact (slug 90d52897-c2e2-41bc-a623-2204a6f2a5f0) from `dist/artifact.html`.

Data credits: circuit outlines from bacinger/f1-circuits (MIT); official corners and start lines from F1 timing data via TracingInsights; surroundings from OpenStreetMap (ODbL, © OpenStreetMap contributors).

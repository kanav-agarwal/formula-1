# Grand Prix 26: browser F1 racing game

A single-page three.js (r128) F1 game with every circuit on the 2026 calendar, plus Bahrain and Jeddah as bonus circuits. It has AI races, race rules, a race engineer, damage and offline play. It's played on desktop and phones (tilt or touch steering).

- Live: https://kanav-agarwal.github.io/formula-1/ (GitHub Pages from `main`, repo root).
- The old copy in kanav-agarwal/flappy-bird (`vegas-f1/`) was removed in December 2026. Don't deploy there.
- Also published as a claude.ai artifact (slug `90d52897-c2e2-41bc-a623-2204a6f2a5f0`). That can only be republished from claude.ai, not from Claude Code.

## Layout
- `index.html`, `sw.js`, `manifest.webmanifest`, `icon-*.png`: the **built**, deployed game. Never edit these by hand; they come from `src/build.py`.
- `src/vegas-f1.html`: **the game source**. One file: HTML, CSS and all game JS. The name is historical.
- `src/build.py`: inlines three.js, the post-processing passes (`postfx.js`), fonts, textures (`texb64.js`), `tracks.js` and `envdata.js` into `dist/index.html` (GitHub, with a service worker) and `dist/artifact.html` (no service worker).
- `src/tracks.js`: every circuit:
  - `pts`: outline in metres, x east, y north, from origin `o` = [lon, lat]. It starts at the **official start/finish line**.
  - `tn`: official corners as [[lap fraction, label]].
  - Also `len`, `laps`, `turns`, `type` (street/park/perm), `tod` (day/sunset/night), `cal` (2026 round; 0 = bonus).
- `src/env/<id>.js`: real surroundings per circuit (OpenStreetMap + SRTM), 23 circuits, ~6 MB in total. Each sets `window.F1ENV[id]`.
- `src/envdata.js`: a tiny loader that `document.write`s only the current circuit's `env/<id>.js` before the game script runs. The GitHub build inlines it with content-hash URLs and copies `env/` to `dist/env/`. The artifact build has no surroundings (generic scenery). Missing or offline files fall back to generic scenery.
- `src/tools/`: data tools.
  - `fetch_env.py`: OpenStreetMap + elevation into `src/cache/env/*.json` (raw Overpass downloads are cached as `src/cache/*.osm.json`; both are git-ignored). `pack_env.py` turns those into `src/env/<id>.js` and rewrites the `envdata.js` loader.
  - `conv.py`, `prep.js`, `fitturns.js`: how `tracks.js` was made. Don't rerun them unless rebuilding the circuits; `fitturns.js` needs the TracingInsights corner files.
- `src/cache/`: cached downloads (SRTM elevation for 23 circuits).
- `src/tests/`: Playwright scripts, with repo-relative paths. They write `src/dbg3.html` and `src/shots/` (git-ignored) and use Playwright's bundled Chromium.

## Setup and build
```bash
cd src
npm pack three@0.128.0 && mkdir -p vend && tar xzf three-0.128.0.tgz -C vend
npm pack @fontsource/titillium-web@5.3.0 && mkdir -p fnt && tar xzf fontsource-titillium-web-5.3.0.tgz -C fnt
pip install shapely playwright pillow   # Pillow makes the icons
python3 build.py                        # writes src/dist/  (on Windows set PYTHONUTF8=1 first)
```
`vend/`, `fnt/` and `dist/` are git-ignored. To play the source directly, open `src/vegas-f1.html` from a local web server; it loads three.js from a CDN and the side scripts by relative path.

## Deploy
1. `python3 src/build.py`.
2. Copy `src/dist/index.html`, `src/dist/sw.js` and the `src/dist/env/` folder to the repo root, plus the manifest and icons if they changed. (On Windows, `build.py` falls back to a different icon font, so don't copy the icons from a Windows build.)
   - The service worker keeps `env/*.js` in its own `f1-env` cache, which survives game updates, and prefetches every circuit in the background so all circuits work offline.
3. Commit and push to `main`. Pages updates in about a minute.

`sw.js` gets a new cache version on every build, so phones pick up the update.

## Testing
Headless Chrome with SwiftShader:
- **Debug page:** `tests/mkdbg.py` builds `dbg3.html`, which exposes `window.__t` with car, ai, settings and track arrays, plus `adv(seconds)`. `adv` steps physics at 120 Hz with an autopilot.
- **Settings for tests:** use `gfx:'perf'`, because shadows are very slow in SwiftShader. The autopilot only steers with `steer:'touch'`. Use `assist:'full'` for automatic pedals.
- **Test artifacts:** lap times recorded through `adv()` are wrong, because lap timing runs in the render loop. Ignore them.
- **Scripts:**
  - `tall.py`: loads and drives every circuit.
  - `trace2.py`: full AI race.
  - `tview.py id:tod:seconds`: cockpit screenshots.
  - `taer.py`: aerial shots.
  - `tbrake.py`: brake-assist comparison.
  - `tgap.py`: gap stability.
  - `thome.py` / `ttravel.py`: home screen and circuit switching.
  - `tspot.py id:corner[:r|:lit]`: cockpit shot 90 m before a named corner (`@-30` = metres from the start line).
  - `tpit.py [track]`: slow-motion frames of a player pit stop. `tpitdelta.py`: delta and ghost through a stop. `tpitai.py ids`: many cars pitting at once with crews rendering. `tmarsh.py track [lap] [wallV]`: marshals and crane clearing a crash. `tpitrun.py track [aerial]`: chase-cam or fixed views of the pit lane (`window.CAMFIX` fixes the camera).
  - `agent_drive/tsc2.py ids laps`: AI races logging Safety Car / VSC / red flag time; `tsc.py`: one Safety Car period from deploy to green. `tscstop.py ids`: logs any time the field crawls under a Safety Car. `tpitlane.py ids|all`: the player through the pit lane (Box called, and steering in), counting wall touches and deleted laps. `tpitwall.py`, `tpitgeo.py`: where the pit autopilot touches walls; curvature round the start line. `tresults.py [pos]`: the race-finish screen.

## How the code is organised (search these comments in `src/vegas-f1.html`)
- `// ---------- track:`: track selection (`SET.track`, or `#trk=` in the URL), outline into `PX/PZ/HD/KA` samples (N ≈ length/2, 2 m apart), speed profiles `VL/VP/VF`.
  - `turnIdx`/`TLAB` hold the official corners; `autoTurns()` is the fallback, used only for Madring.
- `real track width`: `TWID` holds each circuit's real full width in metres plus narrower/wider sections by official corner. `HWI[i]` is the half-width at every point (the car model is 2.0 m wide, so ratios match real life); `HW` is only the mean. Walls sit `RUNO` beyond the edge. `BARR`/`WHI`/`FHI`: wall and fence heights per point, with real tall walls (Baku castle, Mexico stadium, Interlagos straight). Widths are approximate published figures; adjust `TWID` if better data turns up.
- `each point gets its own wall distance`: `WL_/WR_` per-point walls (halfway to a neighbouring section), `XING` (Suzuka crossover), `nearTrack`, `surfAt` (grass/gravel run-off).
- `PS`: pit side (+1 right, −1 left) by the "inside of the lap" rule, with Suzuka overridden to the right. Not verified against every real circuit.
- `real surroundings from OpenStreetMap`: renderer for `envdata.js`. It makes the terrain mesh with a land-cover texture, extruded buildings with real heights, water, mapped forests and trees. Generic random scenery switches off when data exists.
- `TEAMS`, `TEAM_ORDER`, `DRIVERS`, `LEVEL`: 2026 grid and pace. The player is `car` (Red Bull, VER). Each team also has `ls`/`hs` (slow/fast-corner grip), `trac`, `brk`, `tw` (tyre wear), `heat` (tyre heating), `ers` (energy recovery) and text strengths `s` / weaknesses `w`, shown by `carCard()` in the Grand Prix menu.
- `pit lane:`: the pit complex is an entry road, the pit lane and an exit road, all on the pit side `PS`.
  - Per point: `PRC` (road centre), `PRW` (half width), `PWI` (pit wall, 0 = none), `PWO` (outer wall). The pit-side `WR_`/`WL_` follow them inside the pit complex (`pRegion`, `pOff`).
  - Placed per circuit: `PB0` slides the row of boxes and the pit building to the straight part of the pit straight, and `PE0..PE1` (entry, `PE1` = speed limit line) / `PX0..PX2` (`PX0` = end of the limit, `PX2` = merge) slide and shorten so the offset lane never folds in a bend (`pSafe`, curvature toward the pit side `PKP`). Bends that can't be avoided are clamped.
  - A car is in the pits once it crosses into the entry road with Box called, or drives over the pit entry line itself (the mouth is not run-off for track limits). `pitControls` drives the road, brakes for the road's own bends (`PVM`) and to 80 km/h by the line, and hands back control only after the exit road has merged, so the lap is never deleted. Wall contact in the pit lane does not cost the lap.
  - Scenery: pit-road surface, entry/exit lines and gore hatching, fast/working lane divider, painted boxes, nose barriers (`PNOSE`), team pit-wall stands, speed-limit and PIT signs, and the pit exit light (`pitLights`: red under a red flag or while the Safety Car train passes the exit (`pitExitRed`, cars wait at the line); blue flashing when traffic is coming).
- `pit crew`: `makeCrew`/`animCrew` build and animate a 21-person crew at each car's box. Per wheel there is a kneeling gunner, a tyre-off man and a tyre-on man, plus front and rear jack, two stabilisers, two front-wing men and the chief mechanic. The box also has a painted floor box, the team's open garage (`garageTex`) and overhead release lights.
  - Figures are jointed (`crewFig`, poses in `PO`, `setP`). The hands are placed with two-bone IK (`reach`/`grip`) onto wheel guns, tyres and jack handles.
  - The timeline from the stop is in `PC`. `crewLift(c)` sets how high the car sits on the jacks. Lights go green only when release is allowed (`c.held` marks an unsafe-release hold).
  - The crew runs out of the garage as the car approaches (new tyres in blankets) and walks back in afterwards; then `dropCrew` removes it.
  - `PITCAM`: a TV shot from the pit wall during the player's stop. The HUD shows the stationary time instead of the lap delta. `pitLap` marks in-laps and out-laps: the delta reads IN LAP / PIT LANE / OUT LAP and the ghost is hidden.
  - `window.TSC` slows the game down for tests.
- `marshals and recovery`: every stopped car (and, under a VSC or Safety Car, every field of debris) is an incident in `INCS` (`addInc`, `incTick`).
  - Marshals in orange sweep up debris; a crane behind the barrier lifts the car over it (`marshalsTick`, built only near the camera). The car is recovered when the incident ends, then race control announces "Track clear".
  - `incidentCall` is the race director: a car stopped in a wide run-off gets a VSC; a car stuck at the track edge, heavy debris or a lap-1 crash gets the Safety Car; multiple cars or barrier damage get a red flag.
  - The VSC lasts until the track is clear (then its 4 s warning). "Safety Car in this lap" needs a clear track and a bunched field, and is never called with the Safety Car already at the pit entry. Fallbacks: 90 s if clear, 200 s otherwise.
  - `scFollow`: the queue is anchored at the Safety Car (at the restart, at the leader); no car follows anything beyond it. Without that the queue closed into a loop round the lap and ground to a halt.
  - Not modelled yet: lapped cars unlapping themselves behind the Safety Car.
- `trackside detail`: ad boards (made-up brands), fence posts, start-light gantry (`GANTRY`, lit from `lightsT`), paddock marquees (avoid `ENVB` map buildings), and `HILLS`, the distant hill ring.
- `function phys(`: 120 Hz car physics shared by player and AI. `gripOf`, `dmgFx`/`dmgSpeed` (damage effects), `aLatD`/`aBrkD` (grip and braking limits).
- `braking assist`: `assistBrake()` brakes only when the speed can't be shed in time for a corner ahead. It uses current grip and smoothed curvature `KS`. Race-control caps (VSC, SC, red flag, formation, double yellow) still use target speeds.
- `timing:`: `stampPass`, `passTime`, `timeGap`. Each car stores the time it passed every 2 m point. Gap = how long ago the car ahead was where this car is now. Used by the HUD gaps, the engineer and the 1-second Overtake Mode check.
- `film-style grade`: post-processing (contrast, toning by time of day, vignette, speed blur). Runs only on Balanced/Ultra.
- `track wear`: rubbered racing line, braking marks, patches.
- `woodland`, `palm trees`: trees. `city blocks`: generic buildings when there is no map data.
- `home: Grand Prix preview`: home screen, 2026 calendar strip, `travel()` (saves the circuit and reloads).
- Rules/flags (VSC, SC, red flag, yellows, penalties), the race engineer (radio queue, speech), damage (`breakPart`, `bendPart`, debris).

## Data credits (keep in README)
- Circuit outlines: bacinger/f1-circuits (MIT).
- Official corners and start lines: F1 timing data via TracingInsights.
- Surroundings: OpenStreetMap (ODbL, © OpenStreetMap contributors).
- Elevation: SRTM via OpenTopoData.

## Open work (most wanted first)
1. **Surroundings polish.** Real OpenStreetMap surroundings are live for 23 circuits (Las Vegas keeps its hand-made Strip). Left to do, from the visual audit:
   - Map grandstands (building type 6) are solid boxes; build stepped tiers facing the track with a roof.
   - Split building geometry into tiles so frustum culling works (Monaco/Baku/Singapore are ~550k triangles on Performance).
   - Water shader with Fresnel sky reflection; a distant skyline/hill ring to hide the edge of the map area.
   - Catch fencing, tyre/Tecpro barriers, painted run-off, pitched roofs and OSM building colours.
   - Spa, Austria and Monaco hills are flattened within ~300 m of the track because the track itself is flat (see item 3).
2. **Car model.** It's the weakest visual next to F1 26. It's a hand-built loft model whose part names are used by the damage system (`breakPart`/`bendPart` ranges), so keep part names when rebuilding.
3. **Track elevation.** The tracks are flat, so there's no Eau Rouge climb. Idea: a height field from the cached elevation, displacing geometry in the vertex shader, plus a slope term in `phys`.
4. **More F1 26-style visuals:** cockpit camera with halo, sun glare, tyre smoke, heat haze, rain and spray, marshals.
5. **Pit side per circuit:** verify `PS` against real pit lanes, especially Monaco and Montreal. The pit complex is still a generic shape placed round the start line, not each circuit's real pit lane.
6. **Madring corners:** no official corner data has been published yet; replace `autoTurns()` there when it is.
7. **Lap-1 traffic:** AI cars still pile up in some first corners (Silverstone Village/Loop). The AI holds its line when another car is within 25 m, keeps a time-to-contact gap and a car width alongside; tune `aiDrive` further with `src/tests/agent_drive/race.py` (with `lap.py` for one assisted lap per circuit; `src/tests/agent_vis/shot2.py` takes scenery screenshots and stats).
8. **AI difficulty:** the new brake assist makes assisted laps faster, so the default AI level may need raising.

## Conventions
- The owner wants every change deployed: build, then push to formula-1.
- Test across **all circuits**, not just Las Vegas.
- Keep the game a single self-contained HTML file that works offline.
- No real team logos or sponsor marks. Team colours and driver names are fine.

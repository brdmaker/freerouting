---
name: freerouting
description: Use when you need to autoroute a KiCad PCB headless with the prebuilt freerouting from the `binaries` branch of brdmaker/freerouting (get the binary, export DSN, route, import SES, check with kicad-cli DRC, render a PNG), or to tune routing results (via-to-pad spacing, vias, passes, optimizer, priority nets, planes).
---

# freerouting headless with KiCad

Prebuilt freerouting lives on the orphan branch `binaries` of `brdmaker/freerouting`
(`freerouting.jar`, a minimal Java 25 runtime, `freerouting.sh`, `render_board.py`, `check_via_in_pad.py` + `dsnlib.py`, `kicad_dsn.py`).
Tuning recipes: `tuning.md` next to this file.

## 1. Get the binary

Preferred (hash-pinned, installs a launcher): the `kicad-setup` skill of `brdmaker/kicad`
(branch `claude-skills`): `~/.claude/skills/kicad-setup/scripts/setup.sh freerouting`, which gives
`~/.cache/freerouting-skill/bin/freerouting` (use it wherever this skill says `freerouting.sh`).

Manual:

```bash
git clone --branch binaries --depth 1 https://github.com/brdmaker/freerouting.git /tmp/fr-bin
/tmp/fr-bin/freerouting.sh -help      # first run unpacks the bundled JRE (linux-x64 only)
```

Both run `java -Djava.awt.headless=true -jar freerouting.jar --gui.enabled=false "$@"` with the bundled
JRE 25 (system Java 21 cannot run the jar). On other platforms use any Java 25.
The jar logs a harmless warning when its analytics call is blocked; add `-da` to disable analytics.

## 2. KiCad -> DSN

With the `kicad-cli` skill (bundled KiCad 10 `kicad-cli`):

```bash
kicad-cli pcb export specctra -o board.dsn board.kicad_pcb
```

Before exporting: remove old tracks/vias you want rerouted; avoid characters like Ω, µ, Φ in net names.
(Without that skill any KiCad 10 `kicad-cli` works; older KiCad: `pcbnew.ExportSpecctraDSN(board, path)`.)

## 3. Route

```bash
/tmp/fr-bin/freerouting.sh -de board.dsn[+board.kicad_dru][+board.kicad_pro] -do board.ses \
    --router.autorouter.max_passes=30 \
    --router.autorouter.via_in_pad=false --router.autorouter.via_touching_pad=false -da
```

**Vias under pads are NOT allowed here: always pass both `via_in_pad=false` and `via_touching_pad=false`.**
By default freerouting decides by itself: if the input DSN already contains one via inside or touching an
SMD pad (common in KiCad boards, and the router also writes the board's existing vias back), it switches
via-in-pad on and logs `The board's own vias decide: router.autorouter.via_in_pad = true.` The router then
puts vias in pads everywhere. In a controlled test (bare 4-layer board plus ONE via seeded in a pad) the default
run placed 209 vias under pads, 10 more with the drill hole in a pad and 13 touching; with both flags set to
`false` it placed none. Only an explicit `false` overrides the auto-detection (leaving the flags out does not).
Set them on the command line (tested). Check the log
afterwards: the line `own vias decide` must NOT appear. Pre-existing vias in the DSN `(wiring ...)` are fixed
copper and stay where they are; if they sit in pads, fix or remove them in KiCad (or strip the wiring block to
reroute from scratch), then verify with step 4.

- `-de a.dsn+a.kicad_dru+a.kicad_pro`: the `.kicad_dru` (custom clearance rules) and `.kicad_pro`
  (min track width -> `--router.neck_width_um`) are **not** read unless given explicitly. KiCad does
  not write either into the DSN, so always pass them when the board has custom rules.
- Output format follows the extension: `.ses` (KiCad), `.dsn`, `.scr` (Fusion).
- Copper already in the DSN `(wiring ...)` is treated as fixed. To reroute from scratch, empty that block first.
- `-drc report.json` writes freerouting's own DRC in KiCad JSON schema. With `-drc` it only CHECKS the loaded
  board (`-de board.dsn+board.ses`, a ~30 s full-board check) and exits: it does not route.
- `--router.optimizer.enabled=false` skips optimization (fast first look).
- Read the log: "Auto-routing stage completed ... (N unrouted and V violations)" must be 0 and 0.
  A run that ends with unrouted nets still writes a .ses: do not import blindly.

## 4. SES -> KiCad, check

Importing the SES is the one step `kicad-cli` cannot do, and the bundled KiCad 10 build has no Python
`pcbnew`. Options: KiCad GUI (PCB Editor: File > Import > Specctra Session), or a KiCad install whose
Python has `pcbnew`:

```bash
python3 kicad_dsn.py import board.kicad_pcb board.ses board_routed.kicad_pcb    # kicad_dsn.py is untested
```

Then check with the `kicad-drc` skill (`kicad-cli pcb drc`), and render a quick look from the files
you already have (needs Pillow):

```bash
python3 -I render_board.py board.dsn board.ses routed.png
```

### Verify: no vias under pads (required after every routing run)

```bash
python3 -I check_via_in_pad.py board.dsn board.ses --touch    # needs dsnlib.py next to it; exit code 1 on failure
```

It reads the pads from the DSN and the vias from the SES (and the vias already in the DSN `(wiring ...)`; add
`--ses-only` to skip those) and prints `IN-PAD` (via centre inside a pad outline, any layer), `HOLE` (drill hole
overlaps a pad) and, with `--touch`, `TOUCH` (via copper overlaps a pad, 5 um tolerance), each with the via
position and the pad. The last line must read `OK: no vias under pads` with all three counts at 0. If not: the
two `via_*_pad=false` flags were missing, the DSN already had vias in pads, or the board was routed by an
older run; rerun with the flags, or move the listed vias in KiCad. The check is geometric (pad outlines from the
DSN), not a DRC; KiCad's own DRC still has to pass.

KiCad's DRC is the authority, not freerouting's score and not the PNG. Look at `routed.png` yourself.

## 5. Tune

See `tuning.md`. Change one thing per run, compare unrouted/violations, via count, run time.

## Limits (honest)

- Verified: the jar + bundled JRE routing a KiCad 10 DSN (2-layer, 120 nets, 0 unrouted, no
  violations) and the DSN `smd_via` clearance rule. Facts about `kicad-cli pcb export specctra` and the
  missing SES import / `pcbnew` come from the `kicad` fork's `kicad-cli` skill and its source.
- NOT verified: `kicad_dsn.py`, KiCad importing the SES, and the `.kicad_dru` / `.kicad_pro` options of the
  new master. Test them once on your board before relying on them.

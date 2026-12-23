# freerouting binaries (orphan branch)

Prebuilt headless-capable freerouting, built from branch `brdmaker` of this repo (@ `64680f85`: `master` @ `4b889972`, v2.6.1-SNAPSHOT, plus our patches, listed in `BRDMAKER.md` on that branch). Current patch: a bounded loop in `Simplex.calcDivisionLines`, which otherwise hangs the autorouter forever on some boards.

| File | What |
|---|---|
| `freerouting.jar` | patched fat jar (`./gradlew executableJar -x test`), needs Java 25 |
| `linux-x64/jre25-freerouting-linux-x64.tar.xz` | minimal JRE 25 (jlink, ~60 MB unpacked) from Oracle JDK 25.0.5; unpacks to `rt/` |
| `skills/freerouting/` | Claude skill: KiCad workflow (`SKILL.md`) + tuning guide (`tuning.md`); copy the folder to `.claude/skills/` |
| `check_via_in_pad.py`, `dsnlib.py` | checks a routed DSN+SES for vias under/touching pads (exit 1 on failure); tested on routing results |
| `kicad_dsn.py` | pcbnew helper to import a routed SES into a board (needs a KiCad Python with `pcbnew`; DSN export is `kicad-cli pcb export specctra`); untested |
| `freerouting.sh` | unpacks the JRE on first use and runs the jar headless |

Use: `./freerouting.sh -de board.dsn -do board.ses -mp 20`

JRE modules: java.base, desktop, logging, naming, net.http, sql, xml, management, prefs, scripting,
security.jgss, compiler, jdk.unsupported, jdk.crypto.ec, jdk.management, jdk.jfr.

Verified (2026-12-23 build): the 4-layer 289-net KiCad 10 board that hangs plain master (stuck in `Simplex.calcDivisionLines`) completes pass 1 in ~4.5 min (53 unrouted, pre-routed copper kept); a 2-layer 120-net board routes with 0 unrouted, 0 violations and, with via-in-pad off, no vias under pads; the `app.freerouting.geometry.*` unit tests pass (other tests were not run).
Note: the jar tries analytics calls on start; they fail harmlessly when the network blocks them.

## Render a routed board

`python3 -I render_board.py board.dsn board.ses out.png` (needs Pillow) draws one panel per copper layer (bottom layer mirrored; 2 to 6 layers)
side by side. Quick visual check only; run the design rules check in your EDA tool.

# freerouting binaries (orphan branch)

Prebuilt headless-capable freerouting, built from branch `brdmaker` of this repo (@ `64680f85`: `master` @ `4b889972`, v2.6.1-SNAPSHOT, plus our patches, listed in `BRDMAKER.md` on that branch). Current patch: a bounded loop in `Simplex.calcDivisionLines`, which otherwise hangs the autorouter forever on some boards.

| File | What |
|---|---|
| `freerouting.jar` | patched fat jar (`./gradlew executableJar -x test`), needs Java 25 |
| `linux-x64/jre25-freerouting-linux-x64.tar.xz` | minimal JRE 25 (jlink, ~60 MB unpacked) from Oracle JDK 25.0.5; unpacks to `rt/` |
| `skills/freerouting/SKILL.md` | pointer: the skill (workflow, tuning guide, helper scripts) moved to `brdmaker/brdskills`, `skills/freerouting/` |
| `freerouting.sh` | unpacks the JRE on first use and runs the jar headless |

Use: `./freerouting.sh -de board.dsn -do board.ses -mp 20`

JRE modules: java.base, desktop, logging, naming, net.http, sql, xml, management, prefs, scripting,
security.jgss, compiler, jdk.unsupported, jdk.crypto.ec, jdk.management, jdk.jfr.

Verified (2026-12-23 build): the 4-layer 289-net KiCad 10 board that hangs plain master (stuck in `Simplex.calcDivisionLines`) completes pass 1 in ~4.5 min (53 unrouted, pre-routed copper kept); a 2-layer 120-net board routes with 0 unrouted, 0 violations and, with via-in-pad off, no vias under pads; the `app.freerouting.geometry.*` unit tests pass (other tests were not run).
Note: the jar tries analytics calls on start; they fail harmlessly when the network blocks them.

## Skill and helper scripts

They moved to **brdmaker/brdskills** (`skills/freerouting/`: `SKILL.md`, `tuning.md`, `scripts/render_board.py`, `check_via_in_pad.py`,
`dsnlib.py`, `kicad_dsn.py`). Edit them there; this branch holds only the built files. The `kicad-setup` skill there installs the
jar and runtime from here (hash-pinned) and copies the helpers next to the launcher.

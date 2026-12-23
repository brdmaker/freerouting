# brdmaker branch: our patched freerouting

`master` of this fork follows upstream freerouting. This branch, `brdmaker`, is `master` plus our own patches, and is
what the prebuilt binaries on the orphan branch `binaries` are built from.

## Patches on top of master

| Commit subject | Why |
|---|---|
| `fix(geometry): bound the second-projection walk in Simplex.calcDivisionLines` | Upstream loops forever in `Simplex.calcDivisionLines` (the `while (!secondProjectionVisible)` walk wraps around the outer lines when neither exit condition is met), which hangs the autorouter in `DrillPage.getDrills` on some boards (seen on a 4-layer KiCad board: pass 1 never finished, thread stuck at 100% CPU). The walk is limited to one turn; the existing "division not found" path handles it. Logs a few `Simplex.calc_division_lines: division not found` warnings. Not yet reported upstream. |

## Keeping it current

```bash
git fetch origin
git checkout brdmaker
git merge origin/master            # or: git rebase origin/master
# rebuild with JDK 25:
./gradlew executableJar -x test    # build/libs/freerouting-current-executable.jar
```

Then put the jar on the `binaries` branch (see its README: `freerouting.jar`, minimal JRE, scripts, skill) and, if the
KiCad skills pin the jar, update `skills/kicad-setup/freerouting.sha256` in `brdmaker/kicad` (branch `claude-skills`).
When upstream fixes the loop, drop the patch from this table and the branch.

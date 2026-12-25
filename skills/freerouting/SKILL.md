---
name: freerouting
description: Use when you need to autoroute a KiCad PCB headless with the prebuilt freerouting from the `binaries` branch of brdmaker/freerouting (get the binary, export DSN, route, import SES, check with kicad-cli DRC, render a PNG), or to tune routing results (via-to-pad spacing, vias, passes, optimizer, priority nets, planes). Pointer - the skill itself is in brdmaker/brdskills.
---

# freerouting (moved)

This skill and all other agent skills now live in **brdmaker/brdskills**. Do not add or edit skills
here; edit them there. This branch holds only the built files: `freerouting.jar`, the minimal JRE 25 in
`linux-x64/` and `freerouting.sh`.

1. If `/home/user/brdskills` is missing, attach `brdmaker/brdskills` to the session and clone it.
   If it is there, update it: `git -C /home/user/brdskills pull --ff-only`.
2. Read `/home/user/brdskills/skills/freerouting/SKILL.md` and follow it (guide: `tuning.md`; helper
   scripts: `scripts/`, among them `check_via_in_pad.py`).

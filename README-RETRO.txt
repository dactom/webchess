WebChess Mephisto MM V minimal integration patch

Contents: only six modified WebChess files; no ROMs or MAME binary.

Original MAME installation expected at:
/home/dacian/python/retro-chess/mame_emulation

The docker compose bind mount makes this directory available as /opt/retro-mame.
Fedora SELinux :z bind mount may relabel this external directory for shared container access.

Installation (run on Fedora, AFTER backing up existing WebChess files or committing to git):
  cd ~/python/webchess
  tar -xzf ~/webchess-mephisto-mm5-patch.tar.gz
  docker compose up -d --build

To inspect the patch without modifying the application:
  tar -tzf ~/webchess-mephisto-mm5-patch.tar.gz

The MAME executable and ROMs were not redistributed. The patch uses the existing
ROM+Lua plugin under the external MAME directory. Launches native MAME with UCI.
Mephisto difficulty is exposed as THINK TIME, not a calibrated Elo rating.

IMPORTANT: Only Python and JS syntax was checked in the preparation environment.
Live MAME, Docker runtime libraries, UCI play and shutdown are UNVERIFIED there.
MAME can segfault on exit in the supplied build; full lifecycle requires testing.

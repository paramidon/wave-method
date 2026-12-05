# Open problems

Next ID: I13

- **[I1 · wave 2 / task E / feature F1] The shared test fixture does not put the plan on main, so it cannot drive a
  whole night run by itself** — where: `night/tests/support.py:123-174`; expected: a seeded plan that
  `night/run.sh` reads from main and from its tracking branch / got: `seed()` commits it only to the plan branch and
  the run answers "plan folder or README is missing"; `night/tests/test_driver.py` works around it and
  `night/tests/test_night.py` inherits that setup; proposal: merge the plan branch into main and push main in
  `seed()`; status: open
- **[I2 · wave 2 / task E / feature F1] The shared Claude and bubblewrap doubles do not pass the session probe** —
  where: `night/tests/fake_claude.py:72-75`, `night/tests/support.py:22,104-119`, `night/session.sh:171-246`;
  expected: the shared fixtures can run the whole driver / got: the fake reports version 0.0.0 without the required
  flags, the bwrap double runs the isolation probe for real and ignores --chdir, temporary folders under /tmp are
  rejected, and python and socat doubles are missing; the setup of `test_driver.py` works around it; proposal: move
  that setup into `support.py`; status: open
- **[I4 · wave 2 / task E / feature F1] The session probe also runs the project check, and its missing-tool message
  does not name PATH** — where: `night/session.sh:179,245`; expected: probe, sync and project check as separate
  steps, errors naming the executable and PATH / got: `probe_session` ends with `run_check` and prints only the tool
  name; `night/run.sh` compensates (it checks tools itself with PATH, syncs main, then calls the probe); proposal:
  move `run_check` out of `probe_session` and add PATH to its message, or adjust the solution text; status: open
- **[I5 · wave 2 / task E / feature F1] The real Claude CLI has never run under the night driver** — where:
  `night/session.sh`, `night/permissions.json`; expected: the flags, permission rules and the CLI's own sandbox work
  inside the read-only root / got: every run used a scripted double (also in the isolation fix and task G; no real or
  paid call was allowed); proposal: run a first watched night on the target host with a small BUDGET_USD and read its
  journal; status: open
- **[I6 · wave 2 / task F / feature F1] The systemd service and timer have never been installed or started** — where:
  `night/wave-night.service`, `night/wave-night.timer`; expected: the units start the driver at 22:00 and after boot /
  got: the files are only compared with each other and with the driver by tests; `systemd-analyze verify` in WSL
  reported only that `/opt/wave-method/night/run.sh` does not exist there; proposal: install them on the target host
  and start the service once by hand; status: open
- **[I7 · wave 2 / task G / feature F1] Linux outside WSL is not verified** — where: `night/session.sh`; expected:
  isolation works on the target host / got: real isolation ran only on WSL Ubuntu 24.04; a host that restricts
  unprivileged user namespaces (AppArmor on a stock Ubuntu 24.04) was not tried; proposal: run the night tests on the
  target host before the first night; status: open
- **[I8 · wave 2 / task E / feature F1] Three driver behaviours have no test** — where: `night/run.sh:60-64,165`;
  expected: tests for the night window ending during a run, for the refusal of nested mounts and for the refusal of
  credential files / got: none; proposal: add them to `night/tests/test_driver.py`; status: open
- **[I11 · wave 2 / task G / feature F1] The GitHub release check would pass without testing real isolation, and has
  not run on GitHub yet** — where: `.github/workflows/release.yml:38-43`; expected: Linux acceptance tests with no
  skips / got: it runs only on a release tag; the `ubuntu-latest` image lists neither bubblewrap nor socat, so four
  real-isolation tests are skipped (reproduced in WSL by hiding both tools); proposal: decide whether to add a step
  before "Run checks" that installs both and allows unprivileged user namespaces, or not to count a green release as
  acceptance; status: open
- **[I12 · wave 2 / task G / feature F1] Two acceptance claims are not pinned by a permanent whole-run test** —
  where: `night/tests/test_git.py:63`, `night/git.sh:366`; expected: tests that a diverged plan in a two-plan queue
  gets no call and no push (case 2) and that a changed or renamed file in a CI folder parks only its feature
  (case 5) / got: the first is tested only at the level of the Git functions and the CI folders have no test; one-off
  probes in WSL behaved correctly; proposal: add two short tests to `night/tests/test_night.py`; status: open

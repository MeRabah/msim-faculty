# Working rules

1. `main` is protected: nobody pushes to it directly except the coordinator. Work on a branch, open a pull request.
2. Branch names: `w<week>-<member>-<task>`, e.g. `w3-b-queues`, `w4-c-simpy`.
3. A PR is merged only if `python -m pytest` passes (GitHub Actions runs it) and the logbook line is filled in.
4. Every input value lives in `config/defaults.yaml`; a scenario is a file in `config/scenarios/`. No hard-coded numbers in scripts.
5. Every figure/table/number comes from a script with a fixed seed. Never edit `figures/`, `results/` or `report/generated/` by hand.
6. Each member writes the report section of the part they own (`report/sections/`, owner noted at the top of each file).
7. Questions go in the GitHub issue of the task, so the answers stay documented.

## Weekly cycle (Sun–Thu)
| Day | Coordinator | Members |
|---|---|---|
| Sun | publishes the week's issues | read the issue, ask questions |
| Mon–Tue | own part | work on their branch |
| Wed | pushes own part | **PR by Wednesday 22:00**, tests passing |
| Thu | review, merge, `python scripts/run_all.py`, logbook | fix review comments |

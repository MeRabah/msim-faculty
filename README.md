# Simulating the Faculty — Modeling and Simulation project 2026–2027

Performance model of the faculty over one working day (7:30–18:00): arrivals, occupation of classrooms,
labs and library, waiting at the cafeteria and the printer, and air quality in a classroom.
Course project of Ghizlane KHABABA, PhD — University Ferhat ABBAS Sétif 1.

| Member | Role | Owns |
|---|---|---|
| Rabah Messai | Coordinator, data & statistics | data, fitting & tests, operational laws, RNG tests, output analysis, report assembly |
| [Member B] | Analytical models | FSMs, λ(t), M/M/c, M/M/1/K, Erlang B, CO₂ model, validation, JMT |
| [Member C] | Simulation code | Markov chain, Petri net/SPN, LCG & variates, SimPy simulator, verification, scenarios, dashboard |

## Install

```bash
git clone https://github.com/MeRabah/msim-faculty.git
cd msim-faculty
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e .                   # numpy, scipy, matplotlib, simpy, pyyaml
pip install pytest
```
Optional: Graphviz (`dot`) for the Markov/Petri graphs, a LaTeX distribution with `latexmk` for the report.

## Reproduce everything

```bash
python -m pytest                   # unit tests
python scripts/run_all.py          # every figure, table and number (~3 min)
python scripts/run_all.py w3       # only the Week 3 scripts
cd report && latexmk -pdf main.tex # the report
```
Open `dashboard/index.html` for the dashboard. All seeds are fixed (`config/defaults.yaml`, `sim.base_seed`).

| Output | Where |
|---|---|
| figures | `figures/<script>.pdf/.png` |
| LaTeX tables | `report/generated/<script>.tex` |
| numbers used in the text | `report/generated/<script>_macros.tex` |
| raw results | `results/<script>.json` |

## Layout

```
config/          defaults.yaml (every input, tagged default/assumed/measured) + scenarios/*.yaml
data/measured/   Week 1 measurement templates  <- type the real data here
data/synthetic/  placeholder data generated from the default table (used until measured/ is filled)
src/msim/        the package (inputs, analytic models, rng, variates, simulator, output analysis)
scripts/         one script per week/task, run in order by run_all.py
tests/           pytest
report/          LaTeX report (sections/ + generated/)
docs/            notes (JMT instructions)
```

## Scripts

| Week | Script | Owner | Produces |
|---|---|---|---|
| 1 | `w1_data.py` | A | measurement templates, placeholder data, data-source table |
| 2 | `w2_input_analysis.py` | A | fits, χ² and K–S tests |
| 2 | `w2_lambda.py` | B | λ(t), expected arrivals |
| 2 | `w2_markov.py` | C | Markov chain: graph, π(t), stationary π |
| 3 | `w3_queues.py` | B | M/M/c, M/M/1/K, Erlang B |
| 3 | `w3_oplaws.py` | A | utilisation law, Little's law |
| 3 | `w3_petri.py` | C | Petri net, reachability graph, invariants, SPN/CTMC |
| 4 | `w4_rng.py`, `w4_variates.py` | A | LCG period and tests, variate checks |
| 4 | `w4_co2.py` | B | Euler/RK4/exact, minimal ventilation |
| 4 | `w4_verification.py` | C | traced small case, conservation |
| 5 | `w5_replications.py`, `w5_welch.py` | A | CIs, number of replications, warm-up |
| 5 | `w5_validation.py` | B | simulator vs analytical models and measurements |
| 5 | `w5_scenarios.py`, `w5_sensitivity.py` | C | scenarios, tornado diagrams |
| 6 | `w6_dashboard.py` | C | dashboard |

## Working rules
See [CONTRIBUTING.md](CONTRIBUTING.md) and keep [LOGBOOK.md](LOGBOOK.md) up to date.

## Use of AI tools
An AI assistant (Claude, Anthropic) was used to help write code and report drafts. This is declared in the
report as required by the project rules; every member must be able to explain any part of the code.

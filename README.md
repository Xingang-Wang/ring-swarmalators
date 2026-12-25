# Ring swarmalators

This package contains Python code and reference images for Figures 1 and 4 of [*Unified Ott-Antonsen framework for stability and bifurcations in ring swarmalators*](https://doi.org/10.1103/gzrs-djfw) by Can Xu, Wenhan Xu, and Xingang Wang, *Physical Review E* **114**, 014212 (2026).

| Figure | Contents |
| --- | --- |
| [1. Collective states](reference_figures/figure_1.png) | [Simulate four states](figure_1_collective_states/simulate_states.py) or assemble the supplied snapshots. |
| [4. Continuous spectrum](reference_figures/figure_4.png) | [Compute the eigenvalues](figure_4_continuous_spectrum/spectrum.py) and plot the spectrum for four coupling strengths. |

## Quick start

Extract the archive and open a terminal in the folder containing this README. Use Python 3.11 or later. The versions in [requirements.txt](requirements.txt) were tested with Python 3.14.4.

**macOS or Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Install the dependencies and run both examples**

```bash
python -m pip install -r requirements.txt
python run_figures.py
```

The default command assembles Figure 1 from the supplied snapshots and computes the four panels of Figure 4. It writes `generated/figure_1.png` and `generated/figure_4.png`. The [reference images](reference_figures/) remain unchanged.

- `python run_figures.py 1` assembles Figure 1 only. To generate new trajectories, use the simulation command below.
- `python run_figures.py 4` recomputes Figure 4 only.
- `python run_figures.py --check` runs both examples and compares the resulting PNGs with their reference images. Fonts and library versions can affect pixel comparisons.

## Figure 1. Simulate the four states

[simulate_states.py](figure_1_collective_states/simulate_states.py) integrates Eqs. (1a) and (1b) using SciPy's adaptive RK45 solver. Each dot on the torus represents one agent at the last sampled time. Position and internal phase give its two angles.

| Panel | State | Spatial coupling J | Phase coupling K |
| --- | --- | ---: | ---: |
| (a) | Desynchronization | 1 | 1 |
| (b) | Phase wave | 1 | 40 |
| (c) | Synchronization | 8 | 9 |
| (d) | Mixed | 9 | 2 |

Try a small run to check the installation. A short run may end before the states develop.

```bash
python figure_1_collective_states/simulate_states.py --agents 32 --duration 2 --seed 42
```

For the original model settings, run the following command. It uses 500 agents per panel, integrates to time 200 and samples every 0.1 time unit. Each derivative evaluation computes all pairwise interactions, so this takes considerably longer than the default build.

```bash
python figure_1_collective_states/simulate_states.py
```

The script also assembles the new panels into `generated/figure_1_simulated.png`. The original simulation did not specify a seed. Use `--seed 42` to repeat a new run in the same environment. The supplied snapshots preserve the original realization.

## Figure 4. Compute the spectrum

The four panel scripts set `J_plus = 6` and use `J_minus = 2, 1, 0.2, 0` in order. [spectrum.py](figure_4_continuous_spectrum/spectrum.py) computes the order parameter for unit Lorentzian half-widths from Eq. (95). To sample the spectrum, it draws velocity and frequency independently and uniformly from -250 to 250 with seed 42 in each panel.

Each pair gives one 4 x 4 matrix from Eq. (98). The script computes 12,000 eigenvalues per panel and prints the first 20. The plot shows real parts from -10 to 10 and imaginary parts from -100 to 100.

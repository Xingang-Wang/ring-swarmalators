"""Compute and plot samples of the continuous spectrum for Figure 4."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
N_TRIALS = 3000
DIST_WIDTH = 500.0
SEED = 42


def calculate_alpha_beta(ratio):
    """Evaluate the two branches of H in Eq. (94) at A/C or B/C."""
    result = np.zeros_like(ratio, dtype=np.complex128)

    # Include the endpoints in the first branch, where the square root vanishes.
    inside = np.abs(ratio) <= 1
    r = ratio[inside]
    result[inside] = np.lib.scimath.sqrt(1 - r**2) + 1j * r

    # The second branch is purely imaginary for real |r| > 1.
    outside = np.abs(ratio) > 1
    r = ratio[outside]
    result[outside] = 1j * (r - np.sign(r) * np.lib.scimath.sqrt(r**2 - 1))
    return result


def sample_spectrum(J_plus, J_minus):
    """Return all four eigenvalues of the matrix in Eq. (98) for each sample."""
    # The Lorentzian case with unit half-widths sets S through Eq. (95).
    radicand = 1 - (4 * J_plus) / (J_plus**2 - J_minus**2)
    if radicand < 0:
        print(f"Warning: negative radicand ({radicand:.4f}). S will be complex.")
    S = np.lib.scimath.sqrt(radicand)
    q = J_plus * S
    p = J_minus * S
    C = q**2 - p**2
    print(f"S={S:.4f}, q={q:.4f}, p={p:.4f}, C={C:.4f}")

    # Probe the spectral support with uniform samples of v and omega.
    # RandomState reproduces the original np.random.seed(42) sequence
    # without changing the caller's global NumPy random state.
    rng = np.random.RandomState(SEED)
    v = rng.uniform(-DIST_WIDTH / 2, DIST_WIDTH / 2, N_TRIALS)
    omega = rng.uniform(-DIST_WIDTH / 2, DIST_WIDTH / 2, N_TRIALS)
    x = v + omega
    y = v - omega

    # Stationary amplitudes in Eqs. (93a) and (93b).
    A = q * x - p * y
    B = q * y - p * x
    alpha = calculate_alpha_beta(A / C)
    beta = calculate_alpha_beta(B / C)

    # Coefficients of the linearized system in Eqs. (100a)-(100d).
    c1 = 1j * x - q * alpha + (p / 2.0) * (np.conj(beta) - beta)
    d1 = 1j * y - q * beta + (p / 2.0) * (np.conj(alpha) - alpha)
    c2 = -(p / 2.0) * alpha
    d2 = -(p / 2.0) * beta

    matrices = np.zeros((N_TRIALS, 4, 4), dtype=np.complex128)
    matrices[:, 0, 0] = c1
    matrices[:, 0, 2] = c2
    matrices[:, 0, 3] = -c2
    matrices[:, 1, 1] = np.conj(c1)
    matrices[:, 1, 2] = -np.conj(c2)
    matrices[:, 1, 3] = np.conj(c2)
    matrices[:, 2, 0] = d2
    matrices[:, 2, 1] = -d2
    matrices[:, 2, 2] = d1
    matrices[:, 3, 0] = -np.conj(d2)
    matrices[:, 3, 1] = np.conj(d2)
    matrices[:, 3, 3] = np.conj(d1)

    # NumPy processes the entire stack of 4 x 4 matrices in one call.
    eigenvalues, _ = np.linalg.eig(matrices)
    return eigenvalues.flatten()


def plot_panel(letter, J_plus, J_minus):
    """Save one labeled panel and print a preview of the eigenvalues."""
    print(f"Figure 4({letter}) with J_plus={J_plus}, J_minus={J_minus}")
    values = sample_spectrum(J_plus, J_minus)
    real, imag = values.real, values.imag

    # Use panel (a)'s layout throughout so the four frames and labels align.
    plt.rcParams["axes.unicode_minus"] = False
    fig, ax = plt.subplots(figsize=(8, 8), facecolor="white")
    ax.plot(real, imag, "ro", markersize=1.5, alpha=1.0)
    ax.set_xlabel("Re", fontsize=16, fontweight="heavy")
    ax.set_ylabel("Im", fontsize=16, fontweight="heavy")
    ax.set_xlim(-10, 10)
    ax.set_ylim(-100, 100)
    for spine in ax.spines.values():
        spine.set_linewidth(2.0)
    ax.tick_params(axis="both", which="major", width=2.0)
    plt.setp(ax.get_xticklabels(), fontweight="heavy", fontsize=18)
    plt.setp(ax.get_yticklabels(), fontweight="heavy", fontsize=18)
    ax.text(0.05, 0.95, f"({letter})", transform=ax.transAxes, fontsize=16,
            fontweight="bold", va="top", ha="left")

    output = ROOT / "generated" / "panels" / f"figure_4{letter}.png"
    output.parent.mkdir(exist_ok=True, parents=True)
    fig.savefig(output, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved {output.relative_to(ROOT)}")

    table = pd.DataFrame({"Real": real, "Imaginary": imag})
    print(f"First 20 of {len(table)} eigenvalues from {N_TRIALS} matrices")
    with pd.option_context("display.precision", 6):
        print(table.head(20))
    # To export all eigenvalues, uncomment the following line.
    # table.to_csv(output.with_suffix(".csv"), index=False)

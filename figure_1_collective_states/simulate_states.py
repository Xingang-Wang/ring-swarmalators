"""Simulate four ring swarmalator states and save the panels of Figure 1."""

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import solve_ivp

# Each entry gives the panel, state name, spatial coupling J and phase coupling K.
STATES = (
    ("a", "Desynchronization", 1.0, 1.0),
    ("b", "Phase wave", 1.0, 40.0),
    ("c", "Synchronization", 8.0, 9.0),
    ("d", "Mixed state", 9.0, 2.0),
)


def simulate_swarmalators(N=500, J=1.0, K=1.0, T=200, dt=0.1,
                          delta_v=1.0, delta_omega=1.0):
    """Integrate Eqs. (1a) and (1b) on a ring with adaptive RK45 time steps.

    The state holds N positions followed by N phases. The two delta parameters
    set the respective Cauchy scales for natural velocities and frequencies.
    The solver samples its solution every dt on the half-open interval [0, T).
    """
    x0 = np.random.uniform(-np.pi, np.pi, N)
    theta0 = np.random.uniform(-np.pi, np.pi, N)
    y0 = np.concatenate([x0, theta0])
    v = delta_v * np.random.standard_cauchy(N)
    omega = delta_omega * np.random.standard_cauchy(N)

    def swarmalator_rhs(t, y, J, K, v, omega, N):
        # Entry (i, j) is the wrapped angular difference from agent i to agent j.
        x = y[:N]
        theta = y[N:]
        x_matrix = np.tile(x, (N, 1))
        theta_matrix = np.tile(theta, (N, 1))
        delta_x = np.arctan2(np.sin(x_matrix - x_matrix.T), np.cos(x_matrix - x_matrix.T))
        delta_theta = np.arctan2(
            np.sin(theta_matrix - theta_matrix.T), np.cos(theta_matrix - theta_matrix.T)
        )
        x_interaction = np.sin(delta_x) * np.cos(delta_theta)
        theta_interaction = np.sin(delta_theta) * np.cos(delta_x)
        x_sum = np.sum(x_interaction, axis=1)
        theta_sum = np.sum(theta_interaction, axis=1)
        dxdt = v + (J / N) * x_sum
        dthetadt = omega + (K / N) * theta_sum
        return np.concatenate([dxdt, dthetadt])

    sol = solve_ivp(
        fun=swarmalator_rhs,
        t_span=(0, T),
        y0=y0,
        args=(J, K, v, omega, N),
        t_eval=np.arange(0, T, dt),
        method="RK45",
    )
    if not sol.success:
        raise RuntimeError(sol.message)
    return sol


def plot_torus(sol, N, view_elev=30, view_azim=30, title="", save_filename=None):
    """Plot the last sampled positions and phases on a torus.

    The original panels have no titles. The title argument is retained for
    callers of the original function.
    """
    final_state = sol.y[:, -1]
    x_final = final_state[:N]
    theta_final = final_state[N:]

    # Position winds around the major circle and phase around the minor circle.
    R_major, r_minor = 2.0, 1.0
    X = (R_major + r_minor * np.cos(theta_final)) * np.cos(x_final)
    Y = (R_major + r_minor * np.cos(theta_final)) * np.sin(x_final)
    Z = r_minor * np.sin(theta_final)

    fig = plt.figure(figsize=(10, 8))
    ax = fig.add_subplot(111, projection="3d")
    u = np.linspace(0, 2 * np.pi, 100)
    v = np.linspace(0, 2 * np.pi, 100)
    u, v = np.meshgrid(u, v)
    x_wire = (R_major + r_minor * np.cos(v)) * np.cos(u)
    y_wire = (R_major + r_minor * np.cos(v)) * np.sin(u)
    z_wire = r_minor * np.sin(v)
    ax.plot_wireframe(x_wire, y_wire, z_wire, color="gray", alpha=0.2, rstride=10, cstride=10)
    ax.scatter(X, Y, Z, c="k", s=10)

    # Keep the same limits and viewing angles across the four panels.
    lim = R_major + r_minor + 0.5
    ax.set_xlim([-lim, lim])
    ax.set_ylim([-lim, lim])
    ax.set_zlim([-lim, lim])
    ax.view_init(elev=view_elev, azim=view_azim)
    ax.axis("off")

    if save_filename:
        fig.savefig(save_filename, dpi=300, bbox_inches="tight")
        plt.close(fig)
    else:
        plt.show()


def main():
    from assemble_figure import assemble

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agents", type=int, default=500,
                        help="Number of agents per panel (default 500).")
    parser.add_argument("--duration", type=float, default=200,
                        help="Integration time (default 200).")
    parser.add_argument("--seed", type=int, help="Optional NumPy seed for a repeatable run.")
    args = parser.parse_args()
    if args.agents < 1 or not np.isfinite(args.duration) or args.duration <= 0.1:
        parser.error("Choose at least one agent and a finite duration greater than 0.1.")
    if args.seed is not None:
        np.random.seed(args.seed)

    folder = Path(__file__).resolve().parents[1] / "generated" / "panels"
    folder.mkdir(exist_ok=True, parents=True)
    for letter, state, J, K in STATES:
        print(f"Simulating Figure 1({letter}) - {state} (J={J}, K={K})", flush=True)
        sol = simulate_swarmalators(N=args.agents, J=J, K=K, T=args.duration)
        plot_torus(sol, N=args.agents, view_elev=45, view_azim=30,
                   save_filename=folder / f"figure_1{letter}.png")
    assemble(simulated=True)


if __name__ == "__main__":
    main()

"""
Rocket Staging Optimisation
---------------------------
Simplified ideal two-stage rocket sizing and delta-v split optimisation.

Model assumptions:
- Ideal Tsiolkovsky rocket equation.
- Constant specific impulse for each stage.
- Structural fraction eps = structural mass / (structural mass + propellant mass).
- No gravity, aerodynamic, steering, residual-propellant, or engine-mass variation losses.
- Delta-v is allocated between the two stages as a design variable.
"""

import math
import matplotlib.pyplot as plt

G0 = 9.80665  # Standard gravitational acceleration, m/s^2


def delta_v(isp, initial_mass, final_mass):
    """Return ideal rocket delta-v in m/s."""
    if isp <= 0 or initial_mass <= 0 or final_mass <= 0:
        raise ValueError("Isp and masses must be positive.")
    if initial_mass <= final_mass:
        raise ValueError("Initial mass must be greater than final mass.")

    return isp * G0 * math.log(initial_mass / final_mass)


def stage_masses(dv, isp, eps, payload):
    """
    Calculate the wet mass of one stage, excluding its payload.

    Returns None if the stage is infeasible for the supplied parameters.
    """
    if dv < 0:
        raise ValueError("Delta-v cannot be negative.")
    if isp <= 0 or payload <= 0:
        raise ValueError("Isp and payload must be positive.")
    if not 0 <= eps < 1:
        raise ValueError("Structural fraction eps must be between 0 (inclusive) and 1 (exclusive).")

    mass_ratio = math.exp(dv / (isp * G0))
    denominator = 1 - eps * mass_ratio

    # A zero or negative denominator means no finite stage mass exists
    # under this idealised structural-fraction model.
    if denominator <= 0:
        return None

    # Initial mass includes the stage and the payload.
    initial_mass = payload * mass_ratio * (1 - eps) / denominator

    # Return stage wet mass only (initial mass minus payload).
    return initial_mass - payload


def two_stage(dv_total, isp1, isp2, eps1, eps2, payload, upper_stage_split):
    """Return two-stage rocket lift-off mass, or None if infeasible."""
    if not 0 < upper_stage_split < 1:
        raise ValueError("Upper-stage split must be between 0 and 1.")

    dv2 = dv_total * upper_stage_split
    dv1 = dv_total * (1 - upper_stage_split)

    # Size the upper stage first; it carries only the payload.
    stage2_mass = stage_masses(dv2, isp2, eps2, payload)
    if stage2_mass is None:
        return None

    # The lower stage carries the upper stage plus the payload.
    stage1_payload = stage2_mass + payload
    stage1_mass = stage_masses(dv1, isp1, eps1, stage1_payload)
    if stage1_mass is None:
        return None

    return payload + stage2_mass + stage1_mass


def best_split(dv_total, isp1, isp2, eps1, eps2, payload,
               min_split=0.05, max_split=0.95, step=0.01):
    """
    Search for the feasible upper-stage delta-v split with minimum lift-off mass.

    The default search tests 5% through 95% in 1-percentage-point increments.
    """
    if not 0 < min_split < max_split < 1:
        raise ValueError("Require 0 < min_split < max_split < 1.")
    if step <= 0:
        raise ValueError("Search step must be positive.")

    best = None
    number_of_steps = round((max_split - min_split) / step)

    for index in range(number_of_steps + 1):
        split = min_split + index * step
        mass = two_stage(
            dv_total, isp1, isp2, eps1, eps2, payload, split
        )

        if mass is not None and (best is None or mass < best[1]):
            best = (split, mass)

    return best


def plot_optimisation(dv_total, isp1, isp2, eps1, eps2, payload,
                      output_file="rocket_optimisation.png"):
    """Plot lift-off mass against upper-stage delta-v share."""
    splits_percent = []
    masses = []

    for i in range(5, 96):
        split = i / 100
        mass = two_stage(
            dv_total, isp1, isp2, eps1, eps2, payload, split
        )
        if mass is not None:
            splits_percent.append(split * 100)
            masses.append(mass)

    optimum = best_split(dv_total, isp1, isp2, eps1, eps2, payload)
    if optimum is None:
        print("No feasible configuration found; graph was not generated.")
        return

    plt.figure(figsize=(10, 6))
    plt.plot(
        splits_percent, masses,
        marker="o", markersize=3,
        label="Rocket lift-off mass"
    )
    plt.scatter(
        optimum[0] * 100, optimum[1],
        color="red", s=90, zorder=3,
        label=f"Optimum split: {optimum[0] * 100:.0f}%"
    )
    plt.xlabel("Upper-stage Delta-v contribution (%)")
    plt.ylabel("Total lift-off mass (kg)")
    plt.title("Two-Stage Rocket Staging Optimisation")
    plt.grid(True, alpha=0.35)
    plt.legend()
    plt.tight_layout()

    plt.savefig(output_file, dpi=300)
    print(f"Optimisation graph saved as: {output_file}")
    plt.close()


def run_sensitivity_experiment(dv_total, isp1, isp2, payload):
    """Compare optimum designs for several structural-fraction pairs."""
    print("\nSTRUCTURAL FRACTION SENSITIVITY")
    test_cases = [
        (0.06, 0.08),
        (0.08, 0.10),
        (0.10, 0.12),
    ]

    for eps1, eps2 in test_cases:
        result = best_split(
            dv_total, isp1, isp2, eps1, eps2, payload
        )
        if result is None:
            print(f"Stage 1 eps={eps1:.2f}, Stage 2 eps={eps2:.2f}: "
                  "No feasible configuration")
        else:
            split, mass = result
            print(
                f"Stage 1 eps={eps1:.2f}, Stage 2 eps={eps2:.2f} | "
                f"Best upper-stage split: {split * 100:.0f}% | "
                f"Lift-off mass: {mass:.2f} kg"
            )


def plot_sensitivity_analysis(dv_total, isp1, isp2, payload):

    test_cases = [
        (0.06, 0.08),
        (0.08, 0.10),
        (0.10, 0.12),
    ]

    labels = []
    masses = []

    for eps1, eps2 in test_cases:

        result = best_split(
            dv_total, isp1, isp2,
            eps1, eps2, payload
        )

        if result is not None:
            labels.append(
                f"Stage 1: {eps1:.2f}\nStage 2: {eps2:.2f}"
            )
            masses.append(result[1])

    plt.figure(figsize=(9, 6))

    plt.bar(labels, masses)

    plt.xlabel("Structural Fractions")
    plt.ylabel("Lift-off Mass (kg)")
    plt.title("Effect of Structural Fraction on Rocket Mass")

    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()

    import os
    os.makedirs("results", exist_ok=True)

    plt.savefig(
        "results/sensitivity_analysis.png",
        dpi=300
    )

    plt.close()

    print("Sensitivity graph saved successfully.")


def compare_single_and_two_stage(dv_total, isp1, isp2,
                                 eps1, eps2, payload, optimum):
    """Compare the selected two-stage design with a single-stage case."""
    print("\nSINGLE-STAGE VS TWO-STAGE COMPARISON")

    # For this comparison, the single-stage case uses the upper-stage
    # engine and structural-fraction assumptions.
    single_stage_mass = stage_masses(dv_total, isp2, eps2, payload)

    if single_stage_mass is None:
        print("Single-stage rocket: NOT FEASIBLE under these assumptions.")
    else:
        single_liftoff_mass = payload + single_stage_mass
        print(f"Single-stage lift-off mass: {single_liftoff_mass:.2f} kg")

    if optimum is None:
        print("Two-stage rocket: NOT FEASIBLE.")
        return

    two_stage_liftoff_mass = optimum[1]
    print(f"Two-stage lift-off mass: {two_stage_liftoff_mass:.2f} kg")

    if single_stage_mass is not None:
        mass_difference = (
            payload + single_stage_mass - two_stage_liftoff_mass
        )
        print(f"Mass difference (single-stage minus two-stage): "
              f"{mass_difference:.2f} kg")


def main():
    # -------------------------
    # Mission / design inputs
    # -------------------------
    dv_total = 9400       # Required idealised total delta-v, m/s
    isp1 = 282            # First-stage specific impulse, s
    isp2 = 348            # Second-stage specific impulse, s
    eps1 = 0.06           # First-stage structural fraction
    eps2 = 0.08           # Second-stage structural fraction
    payload = 1000        # Payload mass, kg

    # -------------------------
    # Basic rocket-equation demo
    # -------------------------
    print("ROCKET EQUATION CHECK")
    demo_dv = delta_v(311, 10000, 1000)
    print(f"Example delta-v: {demo_dv:.2f} m/s")

    # -------------------------
    # Baseline two-stage design
    # -------------------------
    print("\nBASELINE TWO-STAGE DESIGN")
    optimum = best_split(
        dv_total, isp1, isp2, eps1, eps2, payload
    )

    if optimum is None:
        print("No feasible two-stage configuration found.")
        return

    optimum_split, minimum_mass = optimum
    print(f"Optimum upper-stage delta-v share: {optimum_split * 100:.0f}%")
    print(f"Lower-stage delta-v share: {(1 - optimum_split) * 100:.0f}%")
    print(f"Minimum lift-off mass: {minimum_mass:.2f} kg")

    # -------------------------
    # Graph and engineering studies
    # -------------------------
    plot_optimisation(
        dv_total, isp1, isp2, eps1, eps2, payload
    )

    run_sensitivity_experiment(
        dv_total, isp1, isp2, payload
    )

    plot_sensitivity_analysis(
        dv_total, isp1, isp2, payload
    )

    compare_single_and_two_stage(
        dv_total, isp1, isp2, eps1, eps2, payload, optimum
    )


if __name__ == "__main__":
    main()

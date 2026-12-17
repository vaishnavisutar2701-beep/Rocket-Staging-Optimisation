# Rocket Staging Optimisation

## Project Overview

This project develops a simplified mathematical model for optimising the delta-v distribution between two rocket stages.

The objective is to minimise the total rocket lift-off mass while satisfying a specified total delta-v and payload requirement.

## Engineering Objectives

- Implement the Tsiolkovsky rocket equation.
- Calculate individual rocket stage masses.
- Develop a two-stage rocket sizing model.
- Optimise the delta-v distribution between stages.
- Analyse the effect of structural mass fraction.
- Visualise optimisation results using Python.

## Technologies Used

- Python
- Matplotlib
- Mathematical Modelling
- Aerospace Engineering

## Design Parameters

| Parameter | Value |
|---|---:|
| Total Delta-v | 9400 m/s |
| First-stage Isp | 282 s |
| Second-stage Isp | 348 s |
| First-stage structural fraction | 0.06 |
| Second-stage structural fraction | 0.08 |
| Payload mass | 1000 kg |

## Optimisation Results

| Parameter | Result |
|---|---:|
| Optimum upper-stage delta-v share | 58% |
| Lower-stage delta-v share | 42% |
| Minimum lift-off mass | 39,280.45 kg |

## Rocket Staging Optimisation

The optimisation identifies the upper-stage delta-v contribution that minimises the total rocket lift-off mass.

![Rocket Staging Optimisation](rocket_optimisation.png)

## Structural Fraction Sensitivity Analysis

This experiment evaluates how changes in the structural mass fractions of both rocket stages affect the optimised lift-off mass.

| Stage 1 Structural Fraction | Stage 2 Structural Fraction | Optimised Lift-off Mass |
|---:|---:|---:|
| 0.06 | 0.08 | 39,280.45 kg |
| 0.08 | 0.10 | 50,462.54 kg |
| 0.10 | 0.12 | 67,989.85 kg |

The results indicate that increasing the structural mass fractions increases the required lift-off mass.

![Structural Fraction Sensitivity Analysis](results/sensitivity_analysis.png)

## Single-Stage vs Two-Stage Comparison

Under the selected assumptions, the single-stage configuration is infeasible, while the two-stage configuration is feasible.

## Model Limitations

This is an idealised preliminary rocket sizing model.

It does not account for:

- Atmospheric drag
- Gravity losses
- Steering losses
- Detailed engine and tank design
- Variable engine performance

The results should not be interpreted as flight-ready launch vehicle specifications.

## How to Run

1. Install Python.
2. Install the required dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Run the project:

   ```bash
   python rocket.py
   ```
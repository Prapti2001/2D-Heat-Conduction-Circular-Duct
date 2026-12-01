# 2D Steady-State Heat Conduction in a Square Domain with a Circular Hot Duct

## Overview

This project investigates two-dimensional steady-state heat conduction in a square solid domain containing a circular duct maintained at a high temperature.

The Finite Difference Method (FDM) is used to discretize the governing heat conduction equation. Taking advantage of geometric symmetry, only one-quarter of the domain is considered for the numerical solution.

The resulting system of algebraic equations is solved using both a direct matrix method and the Successive Over-Relaxation (SOR) iterative method.

## Physical Problem

A square solid block of width 1 m contains a circular duct of diameter 0.2 m at its centre.

The circular duct wall is maintained at 1200°C, while the outer boundaries of the square domain are maintained at 50°C.

### Computational Parameters

| Parameter | Value |
|---|---:|
| Square block width (W) | 1.0 m |
| Duct diameter (D) | 0.2 m |
| Duct radius (R) | 0.1 m |
| Thermal conductivity (k) | 1.04 W/(m K) |
| Duct wall temperature (Ti) | 1200°C |
| Outer boundary temperature (To) | 50°C |
| Grid spacing (dx, dy) | 0.05 m |
| Computational domain | Quarter-domain |

## Numerical Methodology

The computational procedure consists of the following steps:

1. **Symmetry reduction:** Only one-quarter of the square domain is considered to reduce the computational domain.
2. **Geometry classification:** Grid points are automatically classified as points inside the duct, on the duct wall, or within the solid region.
3. **Automatic node numbering:** Unknown temperature nodes in the solid region are numbered automatically.
4. **Finite Difference Discretization:** The governing equation is discretized using finite difference equations. Special treatment is applied to nodes adjacent to the curved duct boundary using an irregular-star formulation.
5. **Matrix assembly:** The discretized equations are assembled into the linear system A T = b.
6. **Numerical solution:** The system is solved using a direct method and the SOR iterative method.

## Numerical Solvers

### Direct Method

The assembled system of linear equations is solved using NumPy's `numpy.linalg.solve()` function.

### Successive Over-Relaxation (SOR)

The SOR method is implemented to iteratively obtain the temperature distribution.

Parameters used:
- Relaxation factor: 1.5
- Convergence tolerance: 1e-8
- Maximum iterations: 100000

The computational time and convergence behaviour are recorded.

## Results and Analysis

The implementation includes:

- Automatic grid and geometry classification.
- Full-domain temperature distribution reconstructed using symmetry.
- Filled temperature contour plot with labelled isotherms.
- Heat-transfer-rate calculation per unit length.
- Grid-refinement error analysis.
- Estimation of numerical convergence order.

## Grid Refinement Study

The heat-transfer rate is compared for three grid sizes:

- 0.05 m
- 0.025 m
- 0.0125 m

The calculated values are compared against a reference heat-transfer rate of 4456.06 W/m to estimate the percentage error and convergence order.

Note: The heat-transfer values for the three grid sizes are supplied in the script as numerical inputs for this comparison.

## Tools and Libraries

- Python
- NumPy
- Matplotlib
- SciPy

## Repository Contents

- Python implementation of the finite difference solution.
- Temperature distribution and isotherm visualizations.
- Numerical heat-transfer and grid-refinement analysis.


### Full-Domain Temperature Distribution

The following contour plot illustrates the steady-state temperature distribution across the square domain. Isotherms represent lines of constant temperature, showing how heat transfers from the hot circular duct towards the cooler outer boundaries.

![Temperature Distribution with Isotherms](2DSSSquareDomainCircularDuctTemperatureDistribution.png)

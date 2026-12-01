#!/usr/bin/env python
# coding: utf-8

# In[1]:


import numpy as np
import matplotlib.pyplot as plt
import time

# ============================================================
# CHUNK 1
# PHYSICAL DATA + GRID + AUTOMATIC GEOMETRY CLASSIFICATION
# ============================================================


# ------------------------------------------------------------
# 1. PHYSICAL DATA
# ------------------------------------------------------------

W = 1.0              # square block width [m]
D = 0.2              # duct diameter [m]
R = D / 2.0          # duct radius [m]P

k = 1.04             # thermal conductivity [W/(m K)]

Ti = 1200.0          # duct wall temperature [deg C]
To = 50.0            # outer boundary temperature [deg C]


# ------------------------------------------------------------
# 2. GRID SIZE
# ------------------------------------------------------------

dx = 0.05
dy = 0.05


# ------------------------------------------------------------
# 3. QUARTER-DOMAIN
#
# Due to symmetry, we only solve:
#
#       0 <= x <= W/2
#       0 <= y <= W/2
# ------------------------------------------------------------

x_values = np.arange(0.0, W / 2.0 + dx / 2.0, dx)
y_values = np.arange(0.0, W / 2.0 + dy / 2.0, dy)


# ------------------------------------------------------------
# 4. FUNCTION TO CLASSIFY A GRID POINT
# ------------------------------------------------------------

def classify_point(x, y):

    r = np.sqrt(x**2 + y**2)

    # Inside the circular duct
    if r < R - 1e-10:
        return "inside"

    # On the circular duct wall
    elif abs(r - R) < 1e-10:
        return "wall"

    # Otherwise, it is in the solid
    else:
        return "solid"


# ------------------------------------------------------------
# 5. AUTOMATIC NODE NUMBERING
#
# Only solid points become unknown temperature nodes.
#
# Numbering:
#
# First x-column:
#     bottom -> top
#
# Then next x-column:
#     bottom -> top
#
# And so on.
# ------------------------------------------------------------

node_number = {}
node_coord = {}

n = 1

for x in x_values:

    for y in y_values:

        point_type = classify_point(x, y)

        # Ignore points inside the duct
        if point_type == "inside":
            continue

        # Ignore circular-wall points because their
        # temperature is already known (= Ti)
        if point_type == "wall":
            continue

        # Solid point -> assign a temperature number
        key = (round(x, 12), round(y, 12))

        node_number[key] = n
        node_coord[n] = key

        n = n + 1


N = n - 1


# ============================================================
# 6. PRINT BASIC INFORMATION
# ============================================================

print("============================================================")
print("AUTOMATIC GRID + GEOMETRY CLASSIFICATION")
print("============================================================")

print("W  =", W, "m")
print("D  =", D, "m")
print("R  =", R, "m")

print("dx =", dx, "m")
print("dy =", dy, "m")

print()
print("Quarter-domain:")
print("0 <= x <=", W / 2.0, "m")
print("0 <= y <=", W / 2.0, "m")

print()
print("Number of x-grid points =", len(x_values))
print("Number of y-grid points =", len(y_values))


# ============================================================
# 7. COUNT EACH TYPE OF GRID POINT
# ============================================================

inside_count = 0
wall_count = 0
solid_count = 0

for x in x_values:

    for y in y_values:

        point_type = classify_point(x, y)

        if point_type == "inside":
            inside_count = inside_count + 1

        elif point_type == "wall":
            wall_count = wall_count + 1

        else:
            solid_count = solid_count + 1


print()
print("------------------------------------------------------------")
print("GRID-POINT CLASSIFICATION")
print("------------------------------------------------------------")

print("Points inside duct  =", inside_count)
print("Points on duct wall =", wall_count)
print("Points in solid     =", solid_count)

print()
print("Number of unknown temperature nodes =", N)


# ============================================================
# 8. CHECK THE AUTOMATIC NUMBERING
# ============================================================

print()
print("============================================================")
print("AUTOMATIC NODE NUMBERING")
print("============================================================")

print()
print("First 20 numbered nodes:")

for node in range(1, min(N, 20) + 1):

    x, y = node_coord[node]

    print(
        "T{:3d} = ({:.4f}, {:.4f})".format(
            node, x, y
        )
    )


# ============================================================
# 9. CHECK IMPORTANT POINTS
# ============================================================

print()
print("============================================================")
print("GEOMETRY CHECK")
print("============================================================")

test_points = [
    (0.00, 0.00),
    (0.05, 0.00),
    (0.00, 0.05),
    (0.05, 0.05),
    (0.10, 0.00),
    (0.00, 0.10),
    (0.05, 0.10),
    (0.10, 0.05),
    (0.15, 0.00),
    (0.00, 0.15),
    (0.50, 0.50)
]

for x, y in test_points:

    point_type = classify_point(x, y)

    key = (round(x, 12), round(y, 12))

    if point_type == "inside":

        print(
            "({:.2f}, {:.2f}) -> inside -> ignored".format(
                x, y
            )
        )

    elif point_type == "wall":

        print(
            "({:.2f}, {:.2f}) -> wall -> T = Ti = {} C".format(
                x, y, Ti
            )
        )

    else:

        print(
            "({:.2f}, {:.2f}) -> solid -> T{}".format(
                x, y, node_number[key]
            )
        )


# ============================================================
# 10. PLOT THE CLASSIFICATION
# ============================================================

plt.figure(figsize=(7, 7))

for x in x_values:

    for y in y_values:

        point_type = classify_point(x, y)

        if point_type == "inside":

            plt.scatter(
                x, y,
                marker="x",
                s=50
            )

        elif point_type == "wall":

            plt.scatter(
                x, y,
                marker="o",
                facecolors="none",
                s=80
            )

        else:

            plt.scatter(
                x, y,
                marker=".",
                s=40
            )


# Draw the actual quarter-circle

theta = np.linspace(
    0.0,
    np.pi / 2.0,
    200
)

x_circle = R * np.cos(theta)
y_circle = R * np.sin(theta)

plt.plot(
    x_circle,
    y_circle,
    linewidth=2
)

plt.xlabel("x (m)")
plt.ylabel("y (m)")

plt.title("Automatic Geometry Classification")

plt.axis("equal")

plt.xlim(0.0, W / 2.0)
plt.ylim(0.0, W / 2.0)

plt.grid(True)

plt.show()

# ============================================================
# CHUNK 2
# AUTOMATIC MATRIX ASSEMBLY
# ============================================================


# ============================================================
# FUNCTION: GET NODE NUMBER
# ============================================================

def get_node(x, y):

    key = (
        round(x, 12),
        round(y, 12)
    )

    return node_number.get(key, None)


# ============================================================
# FUNCTION: ADD AN UNKNOWN NODE TO MATRIX
# ============================================================

def add_unknown(row, x, y, coefficient):

    node = get_node(x, y)

    if node is not None:

        A[row, node - 1] += coefficient


# ============================================================
# FUNCTION: ADD A NORMAL NEIGHBOUR
# ============================================================

def add_neighbour(row, x, y, coefficient):

    point_type = classify_point(x, y)

    # --------------------------------------------------------
    # Solid point
    # --------------------------------------------------------

    if point_type == "solid":

        add_unknown(
            row,
            x,
            y,
            coefficient
        )

    # --------------------------------------------------------
    # Duct wall
    #
    # Temperature at wall is known.
    # --------------------------------------------------------

    elif point_type == "wall":

        b[row] -= coefficient * Ti

    # --------------------------------------------------------
    # Inside duct
    #
    # We do NOT put this point into the matrix.
    # The irregular-star equation handles the wall.
    # --------------------------------------------------------

    elif point_type == "inside":

        pass


# ============================================================
# FUNCTION: FIND ALPHA
#
# This calculates the fractional distance from the current
# solid node to the circular wall.
#
# The function is used only when the neighbouring grid point
# lies inside the duct.
# ============================================================

def find_alpha(x, y, direction):

    # --------------------------------------------------------
    # Wall in the WEST direction
    # --------------------------------------------------------

    if direction == "west":

        x_wall = np.sqrt(R**2 - y**2)

        alpha = (x - x_wall) / dx

        return alpha


    # --------------------------------------------------------
    # Wall in the EAST direction
    # --------------------------------------------------------

    if direction == "east":

        x_wall = np.sqrt(R**2 - y**2)

        alpha = (x_wall - x) / dx

        return alpha


    # --------------------------------------------------------
    # Wall in the SOUTH direction
    # --------------------------------------------------------

    if direction == "south":

        y_wall = np.sqrt(R**2 - x**2)

        alpha = (y - y_wall) / dy

        return alpha


    # --------------------------------------------------------
    # Wall in the NORTH direction
    # --------------------------------------------------------

    if direction == "north":

        y_wall = np.sqrt(R**2 - x**2)

        alpha = (y_wall - y) / dy

        return alpha


# ============================================================
# CREATE MATRIX AND RHS
# ============================================================

A = np.zeros((N, N))

b = np.zeros(N)


# ============================================================
# ASSEMBLE EQUATIONS FOR EVERY UNKNOWN NODE
# ============================================================

for T_number in range(1, N + 1):

    row = T_number - 1

    x, y = node_coord[T_number]


    # ========================================================
    # 1. OUTER BOUNDARY
    # ========================================================

    if (
        abs(x - W/2) <= 1e-10
        or
        abs(y - W/2) <= 1e-10
    ):

        A[row, row] = 1.0

        b[row] = To

        continue


    # ========================================================
    # CHECK ALL FOUR NEIGHBOURS
    # ========================================================

    west_type = classify_point(x - dx, y)

    east_type = classify_point(x + dx, y)

    south_type = classify_point(x, y - dy)

    north_type = classify_point(x, y + dy)


    # ========================================================
    # 2. SPECIAL NODE ON LEFT SYMMETRY BOUNDARY
    #    AND NEXT TO CURVED WALL
    #
    # This is T1.
    #
    # Equation:
    #
    # 4T_P - T_N - 2T_E = Ti
    # ========================================================

    if (
        abs(x) <= 1e-10
        and
        south_type == "inside"
    ):

        A[row, row] = 4.0

        add_neighbour(
            row,
            x + dx,
            y,
            -2.0
        )

        add_neighbour(
            row,
            x,
            y + dy,
            -1.0
        )

        b[row] = Ti

        continue


    # ========================================================
    # 3. SPECIAL NODE ON BOTTOM SYMMETRY BOUNDARY
    #    AND NEXT TO CURVED WALL
    #
    # This is T28.
    #
    # Equation:
    #
    # 4T_P - 2T_E - T_N = Ti
    # ========================================================

    if (
        abs(y) <= 1e-10
        and
        west_type == "inside"
    ):

        A[row, row] = 4.0

        add_neighbour(
            row,
            x + dx,
            y,
            -1.0
        )

        add_neighbour(
            row,
            x,
            y + dy,
            -2.0
        )

        b[row] = Ti

        continue


    # ========================================================
    # 4. ORDINARY IRREGULAR NODE
    #
    # IMPORTANT:
    #
    # The curved wall usually does NOT contain a grid point.
    #
    # Instead, one neighbouring grid point is inside the duct.
    #
    # Example:
    #
    # T9 = (0.05, 0.10)
    #
    # South neighbour = (0.05, 0.05)
    #
    # which is INSIDE the duct.
    #
    # Therefore the wall is between T9 and that point.
    # ========================================================

    irregular = (
        west_type == "inside"
        or
        east_type == "inside"
        or
        south_type == "inside"
        or
        north_type == "inside"
    )


    if irregular:

        # ----------------------------------------------------
        # Normal distances
        # ----------------------------------------------------

        alpha_W = 1.0
        alpha_E = 1.0
        alpha_S = 1.0
        alpha_N = 1.0


        # ----------------------------------------------------
        # Find the fractional distance to the wall
        # ----------------------------------------------------

        if west_type == "inside":

            alpha_W = find_alpha(
                x,
                y,
                "west"
            )

        elif east_type == "inside":

            alpha_E = find_alpha(
                x,
                y,
                "east"
            )

        elif south_type == "inside":

            alpha_S = find_alpha(
                x,
                y,
                "south"
            )

        elif north_type == "inside":

            alpha_N = find_alpha(
                x,
                y,
                "north"
            )


        # ====================================================
        # IRREGULAR-STAR COEFFICIENTS
        # ====================================================

        C_P = (
            1.0 / (alpha_W * alpha_E)
            +
            1.0 / (alpha_S * alpha_N)
        )


        C_W = (
            1.0 /
            (
                alpha_W *
                (alpha_W + alpha_E)
            )
        )


        C_E = (
            1.0 /
            (
                alpha_E *
                (alpha_W + alpha_E)
            )
        )


        C_S = (
            1.0 /
            (
                alpha_S *
                (alpha_S + alpha_N)
            )
        )


        C_N = (
            1.0 /
            (
                alpha_N *
                (alpha_S + alpha_N)
            )
        )


        # ====================================================
        # We multiply the whole equation by 2.
        #
        # This gives:
        #
        # 2*C_P*T_P
        # -2*C_W*T_W
        # -2*C_E*T_E
        # -2*C_S*T_S
        # -2*C_N*T_N
        #
        # This is convenient because dx = dy.
        # ====================================================

        A[row, row] = 2.0 * C_P


        # ----------------------------------------------------
        # WEST
        # ----------------------------------------------------

        if west_type == "inside":

            b[row] += 2.0 * C_W * Ti

        else:

            add_neighbour(
                row,
                x - dx,
                y,
                -2.0 * C_W
            )


        # ----------------------------------------------------
        # EAST
        # ----------------------------------------------------

        if east_type == "inside":

            b[row] += 2.0 * C_E * Ti

        else:

            add_neighbour(
                row,
                x + dx,
                y,
                -2.0 * C_E
            )


        # ----------------------------------------------------
        # SOUTH
        # ----------------------------------------------------

        if south_type == "inside":

            b[row] += 2.0 * C_S * Ti

        else:

            add_neighbour(
                row,
                x,
                y - dy,
                -2.0 * C_S
            )


        # ----------------------------------------------------
        # NORTH
        # ----------------------------------------------------

        if north_type == "inside":

            b[row] += 2.0 * C_N * Ti

        else:

            add_neighbour(
                row,
                x,
                y + dy,
                -2.0 * C_N
            )


        continue


    # ========================================================
    # 5. LEFT SYMMETRY BOUNDARY
    #
    # dT/dx = 0
    #
    # 4T_P - 2T_E - T_S - T_N = 0
    # ========================================================

    if abs(x) <= 1e-10:

        A[row, row] = 4.0

        add_neighbour(
            row,
            x + dx,
            y,
            -2.0
        )

        add_neighbour(
            row,
            x,
            y - dy,
            -1.0
        )

        add_neighbour(
            row,
            x,
            y + dy,
            -1.0
        )

        continue

    # ============================================================
# 5. BOTTOM SYMMETRY BOUNDARY
#
# dT/dy = 0
#
# The north neighbour is doubled because of symmetry.
#
# 4T_P - T_W - T_E - 2T_N = 0
# ============================================================

    if abs(y - 0.0) < 1e-10:

        A[row, row] = 4.0

        # West
        add_neighbour(
            row,
            x - dx,
            y,
            -1.0
        )

        # East
        add_neighbour(
            row,
            x + dx,
            y,
            -1.0
        )

        # North — doubled because of symmetry
        add_neighbour(
            row,
            x,
            y + dy,
            -2.0
        )

        continue



    # ========================================================
    # 7. ORDINARY INTERIOR NODE
    #
    # 4T_P - T_W - T_E - T_S - T_N = 0
    # ========================================================

    A[row, row] = 4.0

    add_neighbour(
        row,
        x - dx,
        y,
        -1.0
    )

    add_neighbour(
        row,
        x + dx,
        y,
        -1.0
    )

    add_neighbour(
        row,
        x,
        y - dy,
        -1.0
    )

    add_neighbour(
        row,
        x,
        y + dy,
        -1.0
    )


# ============================================================
# MATRIX CHECK
# ============================================================

print()
print("============================================================")
print("AUTOMATIC MATRIX ASSEMBLY COMPLETE")
print("============================================================")

print("Number of unknown nodes =", N)

print("Matrix A shape           =", A.shape)

print("Vector b shape           =", b.shape)


# ============================================================
# FINITE-VALUE CHECK
# ============================================================

print()
print("FINITE-VALUE CHECK")
print("--------------------------------------------")

print(
    "A contains only finite values =",
    np.all(np.isfinite(A))
)

print(
    "b contains only finite values =",
    np.all(np.isfinite(b))
)


# ============================================================
# MATRIX CHECK
# ============================================================

print()
print("MATRIX CHECK")
print("--------------------------------------------")

print(
    "Number of non-zero entries in A =",
    np.count_nonzero(A)
)


# ============================================================
# RHS CHECK
# ============================================================

print()
print("RHS CHECK")
print("--------------------------------------------")

unique_b = np.unique(
    np.round(b, 10)
)

print("Unique RHS values:")

for value in unique_b:

    print(value)


# ============================================================
# IRREGULAR NODE CHECK
# ============================================================

print()
print("--------------------------------------------")
print("IRREGULAR-NODE CHECK")
print("--------------------------------------------")

irregular_nodes = []

for T_number in range(1, N + 1):

    x, y = node_coord[T_number]

    west = classify_point(x - dx, y)
    east = classify_point(x + dx, y)
    south = classify_point(x, y - dy)
    north = classify_point(x, y + dy)

    if (
        west == "inside"
        or
        east == "inside"
        or
        south == "inside"
        or
        north == "inside"
    ):

        irregular_nodes.append(T_number)


print(
    "Number of irregular nodes =",
    len(irregular_nodes)
)

for node in irregular_nodes:

    print(
        f"T{node:3d} = {node_coord[node]}"
    )


# ============================================================
# ALPHA CHECK
# ============================================================

print()
print("--------------------------------------------")
print("ALPHA VALUES AT IRREGULAR NODES")
print("--------------------------------------------")

for node in irregular_nodes:

    x, y = node_coord[node]

    alpha_W = 1.0
    alpha_E = 1.0
    alpha_S = 1.0
    alpha_N = 1.0


    if classify_point(x - dx, y) == "inside":

        alpha_W = find_alpha(
            x,
            y,
            "west"
        )


    elif classify_point(x + dx, y) == "inside":

        alpha_E = find_alpha(
            x,
            y,
            "east"
        )


    elif classify_point(x, y - dy) == "inside":

        alpha_S = find_alpha(
            x,
            y,
            "south"
        )


    elif classify_point(x, y + dy) == "inside":

        alpha_N = find_alpha(
            x,
            y,
            "north"
        )


    print(
        f"T{node:3d} = ({x:.4f}, {y:.4f})"
    )

    print(
        f"    alpha_W = {alpha_W:.6f}"
    )

    print(
        f"    alpha_E = {alpha_E:.6f}"
    )

    print(
        f"    alpha_S = {alpha_S:.6f}"
    )

    print(
        f"    alpha_N = {alpha_N:.6f}"
    )


# ============================================================
# IRREGULAR ROW CHECK
# ============================================================

print()
print("============================================================")
print("IRREGULAR ROW CHECK")
print("============================================================")

for node in irregular_nodes:

    row = node - 1

    print()

    print(
        f"T{node} at {node_coord[node]}"
    )

    for j in range(N):

        if abs(A[row, j]) > 1e-12:

            print(
                f"T{j+1}: {A[row,j]:.6f}"
            )

    print(
        f"b = {b[row]:.6f}"
    )




# ============================================================
# CHUNK 3
# SOLVE THE TEMPERATURE FIELD
# ============================================================

# ============================================================
# DIRECT METHOD
# ============================================================

start_time = time.perf_counter()

T = np.linalg.solve(A, b)

end_time = time.perf_counter()

direct_CPU_time = end_time - start_time

print("Direct Method CPU Time =", direct_CPU_time, "s")

# ============================================================
# SOR ITERATIVE METHOD
# ============================================================

omega = 1.5
tolerance = 1e-8
max_iterations = 100000

T_SOR = np.zeros(N)

start_time = time.perf_counter()

for iteration in range(max_iterations):

    T_old = T_SOR.copy()

    for i in range(N):

        sigma = 0.0

        for j in range(N):

            if j != i:

                sigma += A[i, j] * T_SOR[j]

        T_new = (b[i] - sigma) / A[i, i]

        T_SOR[i] = (
            (1.0 - omega) * T_SOR[i]
            +
            omega * T_new
        )

    error_SOR = np.max(
        np.abs(T_SOR - T_old)
    )

    if error_SOR < tolerance:

        break


end_time = time.perf_counter()

SOR_CPU_time = end_time - start_time


print()
print("============================================================")
print("SOR ITERATIVE METHOD")
print("============================================================")

print("Relaxation factor omega =", omega)
print("Number of iterations    =", iteration + 1)
print("Final error             =", error_SOR)
print("SOR CPU Time            =", SOR_CPU_time, "s")



# ============================================================
# CHECK THE TEMPERATURE SOLUTION
# ============================================================

print("\n============================================================")
print("TEMPERATURE SOLUTION")
print("============================================================")

print("Number of temperatures =", len(T))

print()
print("Minimum temperature =", np.min(T), "C")
print("Maximum temperature =", np.max(T), "C")


# ============================================================
# PRINT ALL TEMPERATURES
# ============================================================

print("\n------------------------------------------------------------")
print("NODE TEMPERATURES")
print("------------------------------------------------------------")

for node in range(1, N + 1):

    x, y = node_coord[node]

    print(
        f"T{node:3d} = {T[node-1]:10.4f} C"
        f"    at ({x:.4f}, {y:.4f})"
    )





# ============================================================
# FULL DOMAIN TEMPERATURE PLOT + ISOTHERMS
# ============================================================

import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import griddata


# ------------------------------------------------------------
# 1. GET QUARTER-DOMAIN NODE DATA
# ------------------------------------------------------------

x_plot = []
y_plot = []
T_plot = []

for node in range(1, N + 1):

    x, y = node_coord[node]

    x_plot.append(x)
    y_plot.append(y)
    T_plot.append(T[node - 1])


# ------------------------------------------------------------
# 2. ADD THE TWO KNOWN WALL POINTS
# ------------------------------------------------------------

x_plot.append(0.0)
y_plot.append(0.1)
T_plot.append(Ti)

x_plot.append(0.1)
y_plot.append(0.0)
T_plot.append(Ti)


# ------------------------------------------------------------
# 3. MAKE THE THREE MIRRORED QUARTERS
# ------------------------------------------------------------

x_full = []
y_full = []
T_full = []

for i in range(len(x_plot)):

    x = x_plot[i]
    y = y_plot[i]
    temp = T_plot[i]

    # Original quarter
    x_full.append(x)
    y_full.append(y)
    T_full.append(temp)

    # Mirror left-right
    x_full.append(-x)
    y_full.append(y)
    T_full.append(temp)

    # Mirror up-down
    x_full.append(x)
    y_full.append(-y)
    T_full.append(temp)

    # Mirror both
    x_full.append(-x)
    y_full.append(-y)
    T_full.append(temp)


# ------------------------------------------------------------
# 4. CREATE A FINE GRID
# ------------------------------------------------------------

x_fine = np.linspace(-0.5, 0.5, 300)
y_fine = np.linspace(-0.5, 0.5, 300)

X, Y = np.meshgrid(x_fine, y_fine)


# ------------------------------------------------------------
# 5. INTERPOLATE TEMPERATURE
# ------------------------------------------------------------

points = np.column_stack((x_full, y_full))

T_fine = griddata(
    points,
    T_full,
    (X, Y),
    method="linear"
)


# ------------------------------------------------------------
# 6. REMOVE THE CIRCULAR DUCT
# ------------------------------------------------------------

inside_duct = X**2 + Y**2 < R**2

T_fine[inside_duct] = np.nan


# ------------------------------------------------------------
# 7. FILLED TEMPERATURE CONTOURS
# ------------------------------------------------------------

plt.figure(figsize=(9, 8))

plt.contourf(
    X,
    Y,
    T_fine,
    levels=40,
    cmap="jet"
)


# ------------------------------------------------------------
# 8. ISOTHERMS
# ------------------------------------------------------------

isotherm_levels = np.arange(100, 1200, 100)

contours = plt.contour(
    X,
    Y,
    T_fine,
    levels=isotherm_levels,
    colors="black",
    linewidths=0.7
)

plt.clabel(
    contours,
    inline=True,
    fontsize=8,
    fmt="%d °C"
)


# ------------------------------------------------------------
# 9. COLORBAR
# ------------------------------------------------------------

# Make full-domain coordinates

X_full = []
Y_full = []
T_full = []

for node in range(1, N + 1):

    x, y = node_coord[node]

    # original quarter
    X_full.append(x)
    Y_full.append(y)
    T_full.append(T[node - 1])

    # mirror left
    X_full.append(-x)
    Y_full.append(y)
    T_full.append(T[node - 1])

    # mirror bottom
    X_full.append(x)
    Y_full.append(-y)
    T_full.append(T[node - 1])

    # mirror bottom-left
    X_full.append(-x)
    Y_full.append(-y)
    T_full.append(T[node - 1])


X_full = np.array(X_full)
Y_full = np.array(Y_full)
T_full = np.array(T_full)

# ============================================================
# ADD 1200 C CIRCULAR BOUNDARY
# ============================================================

theta = np.linspace(0, 2*np.pi, 100)

x_circle = R * np.cos(theta)
y_circle = R * np.sin(theta)

T_circle = np.full(len(theta), Ti)
contour = plt.tricontourf(
     np.concatenate([X_full, x_circle]),
    np.concatenate([Y_full, y_circle]),
    np.concatenate([T_full, T_circle]),
    levels=50,
    cmap="jet"
)

plt.colorbar(contour, label="Temperature (°C)")

# ------------------------------------------------------------
# 10. DRAW FULL CIRCULAR DUCT
# ------------------------------------------------------------

theta = np.linspace(0, 2 * np.pi, 400)

x_circle = R * np.cos(theta)
y_circle = R * np.sin(theta)

T_circle = np.full(len(theta), Ti)

plt.plot(
    x_circle,
    y_circle,
    "k-",
    linewidth=2
)


# ------------------------------------------------------------
# 11. PLOT ALL CALCULATED GRID NODES
# ------------------------------------------------------------

plt.scatter(
    x_full,
    y_full,
    s=12,
    color="black"
)


# ------------------------------------------------------------
# 12. MARK THE DUCT WALL
# ------------------------------------------------------------

plt.scatter(
    [0.1, -0.1, 0.0, 0.0],
    [0.0, 0.0, 0.1, -0.1],
    s=35,
    color="black"
)


# ------------------------------------------------------------
# 13. LABELS
# ------------------------------------------------------------

plt.xlabel("x (m)")
plt.ylabel("y (m)")

plt.title("Temperature Distribution with Isotherms")

plt.xlim(-0.5, 0.5)
plt.ylim(-0.5, 0.5)

plt.axis("equal")

plt.show()




# ============================================================
# HEAT TRANSFER RATE Q/L
# ============================================================

Q = 0.0

# ------------------------------------------------------------
# RIGHT boundary: x = 0.5
# ------------------------------------------------------------

for node in range(1, N + 1):

    x, y = node_coord[node]

    if abs(x - 0.5) < 1e-10:

        # Temperature of point one step inside
        inside_node = node_number[(round(x - dx, 12), round(y, 12))]

        T_inside = T[inside_node - 1]
        T_boundary = T[node - 1]

        q = k * (T_inside - T_boundary) / dx

        Q = Q + q * dy


# ------------------------------------------------------------
# TOP boundary: y = 0.5
# ------------------------------------------------------------

for node in range(1, N + 1):

    x, y = node_coord[node]

    if abs(y - 0.5) < 1e-10:

        # Temperature of point one step inside
        inside_node = node_number[(round(x, 12), round(y - dy, 12))]

        T_inside = T[inside_node - 1]
        T_boundary = T[node - 1]

        q = k * (T_inside - T_boundary) / dy

        Q = Q + q * dx


print()
print("============================================================")
print("NUMERICAL HEAT TRANSFER")
print("============================================================")
Q_full = 4 * Q

print(f"Q/L = {Q_full:.6f} W/m")



# ============================================================
# GRID REFINEMENT STUDY
# ============================================================

grid_size = [0.05, 0.025, 0.0125]       # m

Q_numerical = [
    4832.646549,
    4635.315649,
    4547.654409
]

Q_exact = 4456.06

error = []

for Q in Q_numerical:
    e = abs(Q - Q_exact) / Q_exact * 100
    error.append(e)


print()
print("============================================================")
print("GRID REFINEMENT STUDY")
print("============================================================")

for i in range(3):
    print(
        f"Grid = {grid_size[i]*100:.2f} cm"
        f"    Q/L = {Q_numerical[i]:.4f} W/m"
        f"    Error = {error[i]:.2f} %"
    )


# ============================================================
# ERROR PLOT
# ============================================================

plt.figure(figsize=(7,5))

plt.plot(
    [5, 2.5, 1.25],
    error,
    marker='o'
)

plt.xlabel("Grid size (cm)")
plt.ylabel("Percentage error (%)")
plt.title("Grid Refinement Study")

plt.grid(True)

plt.show()


# ============================================================
# CONVERGENCE ORDER
# ============================================================

Q_exact = 4456.06

E1 = abs(4832.646549 - Q_exact) / Q_exact
E2 = abs(4635.315649 - Q_exact) / Q_exact
E3 = abs(4547.654409 - Q_exact) / Q_exact

p1 = np.log(E1 / E2) / np.log(2)
p2 = np.log(E2 / E3) / np.log(2)

print()
print("============================================================")
print("CONVERGENCE ORDER")
print("============================================================")
print(f"5 cm -> 2.5 cm  : p = {p1:.3f}")
print(f"2.5 cm -> 1.25 cm: p = {p2:.3f}")


# In[ ]:





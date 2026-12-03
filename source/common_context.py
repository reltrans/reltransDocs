import matplotlib
import matplotlib.gridspec as gridspec
import matplotlib.pyplot as plt

import pyreltrans
import numpy as np


def _default_cmap():
    return matplotlib.colors.LinearSegmentedColormap.from_list(
        "custom_gradient",
        ["#0e4386", "#f14860"],  # start and end hex colors
    )


# Trigger the output so it doesn't clutter the documentation with the general
# printout.
rt = pyreltrans.Reltrans()

energy = np.geomspace(0.1, 100, 100)
params = pyreltrans.DCP_Parameters()

flux = rt.dcp(energy, params)


def run_parameter_grid(
    Params,
    name: str,
    v_min: float,
    v_max: float,
    N=10,
    spacing="linear",
    energy=np.geomspace(0.1, 100.0, 500),
):
    params = Params()

    if Params == pyreltrans.DCP_Parameters:
        model = rt.dcp
    else:
        raise ValueError(f"Invalid model parameter type: '{Params}'")

    if spacing == "linear":
        spacer = np.linspace
    elif spacing == "log":
        spacer = np.linspace
    else:
        raise ValueError(f"Invalid spacing: '{spacing}'")

    grid = spacer(v_min, v_max, N)

    output = []
    for v in grid:
        setattr(params, name, v)
        flux = model(energy, params)
        output.append((v, flux))

    return (energy, output)


def parameter_plot(
    Params, name: str, v_min: float, v_max: float, cmap=_default_cmap(), **kwargs
):
    energy, outputs = run_parameter_grid(Params, name, v_min, v_max, **kwargs)

    fig = plt.figure(figsize=(4.5, 3.5), layout="constrained")
    ax1 = fig.add_subplot(111)

    ax1.loglog()
    ax1.set_xlabel(r"Energy [keV]")
    ax1.set_ylabel(r"$E F_E$")

    E = (energy[1:] + energy[:-1]) / 2.0
    dE = energy[1:] - energy[:-1]
    max_len = len(outputs)
    norm = matplotlib.colors.Normalize(vmin=v_min, vmax=v_max)

    for value, flux in outputs:
        color = cmap(norm(value))
        ax1.plot(E, flux / dE * E**2, label=f"{value:.2}", color=color)

    sm = matplotlib.cm.ScalarMappable(norm=norm, cmap=cmap)
    fig.colorbar(sm, ax=ax1, label=name)

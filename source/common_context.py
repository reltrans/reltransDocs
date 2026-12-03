import matplotlib
import matplotlib.gridspec as gridspec
import matplotlib.pyplot as plt
import os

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

os.environ["EMIN_REF"] = "0.2"
os.environ["EMAX_REF"] = "20.0"

energy = np.geomspace(0.1, 100, 100)
params = pyreltrans.DCP_Parameters()

flux = rt.dcp(energy, params)
rt.reset()

params = pyreltrans.DCP_Parameters(flo_hz=1.0, fhi_hz=2.0, mass=10.0, re_im=-4)

flux = rt.dcp(energy, params)
rt.reset()


def run_parameter_grid(
    Params,
    name: str,
    v_min: float,
    v_max: float,
    N=10,
    spacing="linear",
    energy=np.geomspace(0.1, 100.0, 500),
    **kwargs,
):
    params = Params(**kwargs)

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

    grid = spacer(min(v_max, v_min), max(v_max, v_min), N)
    if v_min > v_max:
        grid = np.flip(grid)

    output = []
    for v in grid:
        setattr(params, name, v)
        flux = model(energy, params)
        output.append((v, flux))

    return (energy, output)


def parameter_plot(
    Params,
    name: str,
    v_min: float,
    v_max: float,
    cmap=_default_cmap(),
    lag_flo_hz=1.0,
    lag_fhi_hz=2.0,
    lag_mass=10.0,
    ax1_y_lims=None,
    **kwargs,
):
    energy, outputs = run_parameter_grid(Params, name, v_min, v_max, **kwargs)

    lag_energy, lag_outputs = run_parameter_grid(
        Params,
        name,
        v_min,
        v_max,
        **kwargs,
        re_im=-4,
        mass=lag_mass,
        flo_hz=lag_flo_hz,
        fhi_hz=lag_fhi_hz,
        energy=np.geomspace(0.2, 40.0, 200),
    )

    # Add the time-averaged spectrum
    fig = plt.figure(figsize=(8.5, 3.5), layout="constrained")
    ax1 = fig.add_subplot(121)
    ax1.set_title("Time averaged")

    if ax1_y_lims:
        ax1.set_ylim(*ax1_y_lims)

    ax1.loglog()
    ax1.set_xlabel(r"Energy [keV]")
    ax1.set_ylabel(r"$E F_E$")

    E = (energy[1:] + energy[:-1]) / 2.0
    dE = energy[1:] - energy[:-1]
    max_len = len(outputs)

    norm = matplotlib.colors.Normalize(vmin=min(v_max, v_min), vmax=max(v_min, v_max))

    ax1.set_xlim(np.min(E), np.max(E))

    for value, flux in outputs:
        color = cmap(norm(value))
        ax1.plot(E, flux / dE * E**2, color=color)

    # Add a lag-energy plot
    ax2 = fig.add_subplot(122)
    ax2.set_title(
        f"Lag-energy [Ref: {os.environ.get('EMIN_REF')}-{os.environ.get('EMAX_REF')} keV]"
    )

    lag_E = (lag_energy[1:] + lag_energy[:-1]) / 2.0
    lag_dE = lag_energy[1:] - lag_energy[:-1]

    ax2.set_xlabel(r"Energy [keV]")
    ax2.set_ylabel(r"Lag [ms]")
    ax2.set_xscale("log")
    ax2.axhline(0.0, color="gray", linestyle="dashed")

    ax2.set_xlim(np.min(lag_E), np.max(lag_E))

    for value, lag in lag_outputs:
        color = cmap(norm(value))
        ax2.plot(lag_E, lag / lag_dE * 1000, color=color)

    ax2.text(
        0.05,
        0.95,
        (
            f"$M={lag_mass}~M_\\odot$\n"
            f"$\\nu_\\text{{low}} = {lag_flo_hz}~\\text{{Hz}}$\n"
            f"$\\nu_\\text{{hi}} = {lag_fhi_hz}~\\text{{Hz}}$"
        ),
        transform=ax2.transAxes,
        ha="left",
        va="top",
    )

    sm = matplotlib.cm.ScalarMappable(norm=norm, cmap=cmap)
    fig.colorbar(sm, ax=ax2, label=name)

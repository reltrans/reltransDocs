---
file_format: mystnb
kernelspec:
  name: python3
---

```{code-cell} python
:tags: [remove-cell]
import common_context
```

# How to simulate Reltrans timing data from Python

This guide assumes you have already followed the [Installation instructions](install).

Reltrans includes a simulator, `simrelt`, that produces a mock lag-energy spectrum for the reltransDCp model, with error bars computed for a given instrument, background, exposure time and variability power.
See the Simulators section of the model flavours page for the full list of parameters.

You will additionally need a set of instrument files. For brevity, we can use
the NICER redistribution matrix file (RMF) and ancillary response file (ARF)
from the Reltrans test suite. These can be fetched using a target in the
Reltrans Makefile:

```bash
make instrument-files
```

The instrument files will then live in `./cache/instrument-files`.

## Import the libraries

```{code-cell} python
from pyreltrans import ReltransSimulator, Simrelt_Parameters
```

Also some additional, useful, imports
```{code-cell} python
import os
from pathlib import Path
import numpy as np
from matplotlib import pyplot as plt
```

## Set up the simulator

Save the path of the reltrans repository and of the instrument files:

``` python
RELTRANS_DIR = Path("/path/to/your/reltrans/")
resp_dir = RELTRANS_DIR / "cache" / "instrument-files"
```

```{code-cell} python
:tags: [remove-cell]
import pathlib
RELTRANS_DIR = pathlib.Path("../cache/reltrans/").resolve()
resp_dir = RELTRANS_DIR / "cache" / "instrument-files"
```

Create the simulator by passing the response matrix (`rmf`), the effective area (`arf`) and the background spectrum. The simulator class has the possibility to sets the `RMF_SET`, `ARF_SET` and `BKG_SET` environment variables for you.

```{code-cell} python
sim = ReltransSimulator(
    rmf=str(resp_dir / "nicer-rmf6s-teamonly-array50.rmf"),
    arf=str(resp_dir / "nicer-consim135p-teamonly-array50.arf"),
    background=str(resp_dir / "nicer-powerlaw.1.1e-4.fak"),
)
# the NICER responses are used in this example
```

The reference band of the cross-spectrum is 0.2–10 keV by default. It can be changed with:

```{code-cell} python
sim.set_refband_energies(2.0, 10.0)
```

## Simulate a lag-energy spectrum

### Define the energy grid.
The simulated data points are the bins of this grid, so use a coarser grid than for the model, within the energy range of the
instrument.

```{code-cell} python
energy = np.geomspace(0.5, 10.0, 20)
```

### Define the parameters.
The defaults of `Simrelt_Parameters` describe an AGN (mass of $4.6\times 10^{6} \, M_{\odot}$, frequency range $10^{-5} - 10^{-3}$ Hz, 150 ks exposure). Here we simulate a black hole X-ray binary, with the same parameters as the lag-energy spectrum example of the [Python tutorial]() and a 50 ks exposure:

```{code-cell} python
param_sim = Simrelt_Parameters(h=10.0, mass=10.0, flo_hz=1.0, fhi_hz=2.0, exposure_time=50000, power=0.02, Anorm=0.15, coherence_squared=1.0)
result = sim.simulate_lag(energy, param_sim)
print(result)
```

`print(result)` shows the variability power in the reference band (`pr`,
fractional ${\rm rms}^2$ per Hz), the source count rate (`mur`) and the background count rate (`br`), both in counts per second. Note that we set `Anorm=0.15`. This is the spectral normalisation. It does not affect the lag model at all, it only sets the overall flux, such that increasing `Anorm` has the effect of increasing the reference band count rate `mur`. In this example, the count rate of $\approx 2300~{\rm c} {\rm s}^{-1}$ corresponds to a bright X-ray binary. We set the variability power of the spectral normalisation, in units of squared fractional rms per Hz, to `power=0.02`. This leads to the power in the reference band being `pr`$\approx 0.024$ (similar to `power`, but not exactly the same). The squared coherence of unity is the maximum allowed value, and lower values would increase the uncertainties.


### Plot the simulation

```{code-cell} python
fig, ax = plt.subplots(1, 1, figsize=(10,6))
ax.errorbar(result.energy, result.lag*1000, xerr=result.d_energy, yerr=result.d_lag*1000, fmt='o', color='k', label='simulated')
ax.plot(result.energy, result.lag_true*1000, color='C3', lw=2, label='model')
ax.set_xscale("log")
ax.legend(fontsize=16)

font = 20
ax.set_ylabel(r'Time Lag (ms)', fontsize = font )
ax.set_xlabel(r'Energy [keV] ', fontsize = font )
ax.tick_params(which='major', width=2, length=8, labelsize = font, pad=10)
ax.tick_params(which='minor', width=2, length=5, labelsize = font, pad=10)
for axis in ['top','bottom','left','right']:
    ax.spines[axis].set_linewidth(3)
```


---
file_format: mystnb
kernelspec:
  name: python3
---

```{code-cell} python
:tags: [remove-cell]
import common_context
```

# Python Quickstart

This guide assumes you have already followed the [Installation instructions](install).

## Import the libraries

```{code-cell} python
from pyreltrans import Reltrans, DCP_Parameters
```

Also some additional, useful, imports

```{code-cell} python
import os
import numpy as np
from matplotlib import pyplot as plt
```

## The time-averaged Reltrans model

### Run the model

Define the energy grid

```{code-cell} python
energy = np.logspace(np.log10(0.1), np.log10(100), 1000)
```

Define the reltrans model
```{code-cell} python
rt = Reltrans()
```

Define the parameters and overwrite the height default to set it to 10 Rg and then run the time averaged model
```{code-cell} python
param_time_ave = DCP_Parameters(h = 10)
reltrans_time_averaged_spectrum = rt.dcp(energy, param_time_ave)
```

### Plot the model

```{code-cell} python
fig, ax = plt.subplots(1, 1, figsize=(10,6))
E_spec = (energy[1:] + energy[:-1])*0.5
dE_spec = (energy[1:] - energy[:-1])
ax.plot(E_spec, reltrans_time_averaged_spectrum/dE_spec * E_spec**2, color = 'k', lw = 2)
ax.set_xscale("log")
ax.set_yscale("log")

font = 20
ax.set_ylabel(r'$E F_E$ [keV$^2$ photons/cm$^2$/s/keV]', fontsize = font )
ax.set_xlabel(r'Energy [keV] ', fontsize = font )
ax.tick_params(which='major', width=2, length=8, labelsize = font, pad=10)
ax.tick_params(which='minor', width=2, length=5, labelsize = font, pad=10)
for axis in ['top','bottom','left','right']:
    ax.spines[axis].set_linewidth(3)
```

## Cross-spectrum (lag energy spectrum) Reltrans model

Save the path of the reltrans repository. This is needed to set some of the environment variables, such as the instrument responses (make sure you have run `make instrument-files` during the installation).

```python
import pathlib
RELTRANS_DIR = pathlib.Path("/path/to/your/repo/")
```

```{code-cell} python
:tags: [remove-cell]
import pathlib
RELTRANS_DIR = pathlib.Path("../cache/reltrans/").resolve()
```


<!-- This might work if you didn't use pip install -e .
```{code-cell} python
import pyreltrans
from pathlib import Path
RELTRANS_DIR = Path(pyreltrans.__file__).resolve().parent.parent
```
-->

### Define the environment variables for the cross-spectrum model

To run the cross-spectrum model (e.g. lag-energy spectrum) additional environment variables are needed. Set the instrument responses (`rmf` and `arf`) and the energy boundaries of the reference band for the cross-spectrum.

```{code-cell} python
resp_dir = RELTRANS_DIR / "cache" / "instrument-files"
os.environ["RMF_SET"] = str(resp_dir / "nicer-rmf6s-teamonly-array50.rmf")
os.environ["ARF_SET"] = str(resp_dir / "nicer-consim135p-teamonly-array50.arf")
os.environ['EMIN_REF'] = "2.0"
os.environ['EMAX_REF'] = "10.0"
```

`RMF_SET`, `ARF_SET`, `EMIN_REF` and `EMAX_REF` have no default, so they can be
set after the model has already run. Variables with a default value, such as
`ION_ZONES` and `A_DENSITY`, are read only on the first call, to change them,
call `rt.reset()` first.


Change the parameters (in particular `re_im = 4`) and run the model again
```{code-cell} python
param_lag = DCP_Parameters(mass=10.0, flo_hz=1.0, fhi_hz=2.0, re_im=4)
reltrans_lag_spectrum = rt.dcp(energy, param_lag)
```
### Plot the model

```{code-cell} python
fig, ax = plt.subplots(1, 1, figsize=(10,6))
dE_spec = (energy[1:] - energy[:-1])
ax.plot(E_spec, reltrans_lag_spectrum/dE_spec*1000, color = 'k', lw = 2)
ax.set_xscale("log")
ax.set_ylim(-0.1,1.0)

font = 20
ax.set_ylabel(r'Time Lag (ms)', fontsize = font )
ax.set_xlabel(r'Energy [keV] ', fontsize = font )
ax.tick_params(which='major', width=2, length=8, labelsize = font, pad=10)
ax.tick_params(which='minor', width=2, length=5, labelsize = font, pad=10)
for axis in ['top','bottom','left','right']:
    ax.spines[axis].set_linewidth(3)
```


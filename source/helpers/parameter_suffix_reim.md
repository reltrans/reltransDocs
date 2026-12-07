The ReIm parameter selects the model output mode. The name is derived from
"real" and "imaginary", as it was once used to switch between the real and
imaginary parts of the cross spectrum, though now is used for various different
model modes.

The following values are permitted, with their respective names in the Fortran
and Python bindings:

```{note}
"Folded" in this table refers to whether the **reference** or **subject** band has been
folded through the instrument response. If you are curious why you would only
want to fold the reference band then read on!
```

| Value | Output                               | Name                             | Reference folded | Subject folded |
| ----- | ------------------------------------ | -------------------------------- | ---------------- | -------------- |
| 0     | Time-averaged spectrum               | `TIME_AVG`                       | -                | -              |
| -1    | Real part of the cross spectrum      | `CROSS_SPEC_REAL`                | -                | -              |
| 1     | "                                    | `CROSS_SPEC_REAL_REF_FOLDED`     | Yes              | -              |
| -2    | Imaginary part of the cross spectrum | `CROSS_SPEC_IMAG`                | -                | -              |
| 2     | "                                    | `CROSS_SPEC_IMAG_REF_FOLDED`     | Yes              | -              |
| -3    | Modulus of the cross spectrum        | `CROSS_SPEC_MODULUS`             | -                | -              |
| 3     | "                                    | `CROSS_SPEC_MODULUS_REF_FOLDED`  | Yes              | -              |
| -4    | Lag-energy spectrum                  | `CROSS_SPEC_LAG`                 | -                | -              |
| 4     | "                                    | `CROSS_SPEC_LAG_REF_FOLDED`      | Yes              | -              |
| 5     | Modulus of the cross spectrum        | `CROSS_SPEC_MODULUS_BOTH_FOLDED` | Yes              | Yes            |
| 6     | Lag-energy spectrum                  | `CROSS_SPEC_LAG_BOTH_FOLDED`     | Yes              | Yes            |

For example, for fitting the lag-energy spectrum with the instrumental effects
accounted for, use **6**. If you instead want to compute the theoretical
lag-energy spectrum **without an instrument** (or for a perfectly diagonal
instrument response), then you would use **-4**.

The options with _only_ the reference band folded are useful if you want to
show the difference that the instrument response makes to the shape of the
spectrum without distorting the zero point of the lag. This is shown in the
plot below:

```{code-cell} python
:tags: [remove-input, remove-stdout, remove-stderr]
import os
import pathlib
import dataclasses
import common_context

import matplotlib.pyplot as plt
import numpy as np

import pyreltrans

RELTRANS_DIR = pathlib.Path("../cache/reltrans/").resolve()
resp_dir = RELTRANS_DIR / "cache" / "instrument-files"

energy = np.geomspace(0.5, 3, 200)

os.environ["EMIN_REF"] = str(energy[0])
os.environ["EMAX_REF"] = str(energy[-1])
os.environ["RMF_SET"] = str(resp_dir / "nicer-rmf6s-teamonly-array50.rmf")
os.environ["ARF_SET"] = str(resp_dir / "nicer-consim135p-teamonly-array50.arf")


rt = pyreltrans.Reltrans()

params1 = pyreltrans.DCP_Parameters(mass=10.0, flo_hz=1.0, fhi_hz=2.0, re_im=-4)
lag_m4 = rt.dcp(energy, params1)
rt.reset()

params2 = dataclasses.replace(params1, re_im=4)
lag_p4 = rt.dcp(energy, params2)
rt.reset()

params3 = dataclasses.replace(params1, re_im=6)
lag_p6 = rt.dcp(energy, params3)
rt.reset()

fig = plt.figure(figsize=(5.5, 3.5), layout="constrained")
ax1 = fig.add_subplot(111)
ax1.set_xscale("log")

E = (energy[1:] + energy[:-1]) / 2.0
dE = energy[1:] - energy[:-1]

ax1.set_xlabel(r"Energy [keV]")
ax1.set_ylabel(r"Lag [ms]")
ax1.set_xlim(E[0], E[-1])

ax1.axhline(0.0, color="gray", linestyle="dashed")

cmap = common_context._default_cmap()

ax1.plot(E, lag_m4 / dE * 1000, label=r"$reim=-4$", color=cmap(0.0))
ax1.plot(E, lag_p4 / dE * 1000, label=r"$reim= 4$", color=cmap(0.5))
ax1.plot(E, lag_p6 / dE * 1000, label=r"$reim= 6$", color=cmap(1.0))

ax1.legend(loc="upper right")
# Have no output cell
None
```

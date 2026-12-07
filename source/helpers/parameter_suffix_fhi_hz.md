The two `flo_hz` and `fhi_hz` parameters control the (Fourier) frequency band
in which the lags are calculated. By changing the frequency, different regions
of the accretion disc contribute less or more to a given lag-energy spectrum.

This parameter does not affect the time averaged spectrum.

The frequency should be chosen to approximately match the mass range of the
black hole. As a rough guidance, for $10 M_\odot$, around $1$ to $2$ Hz is a
good starting point, whereas for $10^6 M_\odot$ these should be $10^{-4}$ to
$10^{-3}$ Hz.

```{note}
The frequency range should also be made to match the characteristics of how
your data observational data was reduced. See e.g.  the {doc}`lag fitting
quickstart <ndspec_timing>`, or refer to [Uttley et al.  2014][uttley14] or
[Ingram et al. 2019][ingram19].
```

For example, below is a simulation of the lag from a $M_\text{BH} = 10 M_\odot$
black hole:

```{code-cell} python
:tags: [remove-input, remove-stdout, remove-stderr]
import os
import pyreltrans
import numpy as np
import matplotlib
import matplotlib.gridspec as gridspec
import matplotlib.pyplot as plt
import common_context

cmap = common_context._default_cmap()

os.environ["EMIN_REF"] = "0.8"
os.environ["EMAX_REF"] = "100.0"

rt = pyreltrans.Reltrans()

params = pyreltrans.DCP_Parameters(mass=10.0, re_im=-4, flo_hz=1.0, fhi_hz=2.0)

energy = np.geomspace(0.8, 100, 300)

E = (energy[1:] + energy[:-1]) * 0.5
dE = np.diff(energy)

fluxes = []
freqs = [(1, 2), (35, 40), (110, 130), (300, 320)]
for flo, fhi in freqs:
    params.flo_hz = flo
    params.fhi_hz = fhi
    flux = rt.dcp(energy, params)
    fluxes.append(flux)

fig = plt.figure(figsize=(4.5, 3.5), layout="constrained")
ax1 = fig.add_subplot(111)
ax1.set_xscale("log")

for i, flux in enumerate(fluxes):
    ax1.plot(
        E,
        1000 * flux / dE,
        c=cmap(float(i) / (len(fluxes) - 1)),
        label=f"$\\nu \\in [{freqs[i][0]}, {freqs[i][1]}]~$Hz",
    )

ax1.set_xlim(np.min(E), np.max(E))
ax1.legend()
ax1.set_xlabel("Energy [keV]")
ax1.set_ylabel("Time lag [ms]")

fig.savefig("test.png")
```

As the frequency band goes to higher and higher frequency, the inner regions
closest to the black hole and corona are dominant in the shape of the lag, and
so the shape of the iron line becomes broader from the relativistic and Doppler
shifting effects. Further away from the disc, where the relative motion is
slower and the reflection lines thinner, the shape of the lag also appears
narrower.

[uttley14]: https://scixplorer.org/abs/2014A%26ARv..22...72U/abstract
[ingram19]: https://scixplorer.org/abs/2019MNRAS.488..324I/abstract

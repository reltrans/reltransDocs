# Using Reltrans with nDspec (recommended)

[nDspec](https://ndspec.readthedocs.io/en/latest/) is a Python library for
modelling spectral, timing and spectral-timing X-ray data. **Reltrans** can be
called from nDspec directly, without going through Xspec, which makes it
possible to fit both time-averaged spectra and spectral-timing products, such
as lag-energy spectra, within the same Python environment.

This page shows how to set up Reltrans as an nDspec model and perform some
basic fits. It does not document nDspec itself; for details on the fitting
classes, response handling and Bayesian sampling, see the
[nDspec documentation](https://ndspec.readthedocs.io/en/latest/).

```{note}
This page assumes you have already compiled Reltrans and set the
`RELTRANS_TABLES` environment variable, as described in the
[installation instructions](installation.rst).
```

## Installation

nDspec can be installed from pip:

```{code-block} bash
pip install ndspec
```

If you want to use features that are still in development, follow the
[nDspec installation instructions](https://ndspec.readthedocs.io/en/latest/)
to install it from the repository instead.

nDspec calls Reltrans through its Xspec model interface, so no further
installation is needed: nDspec loads the compiled Reltrans library
(`build/lib/libreltrans.so`, or `libreltrans.dylib` on macOS) together with
the model definitions in `xspec/lmodel_reltrans.dat`. A HEASOFT installation is
still required to compile Reltrans itself.

## Quickstart (recommended)

### Example data

This tutorial uses the example data distributed with the nDspec repository: a
NICER observation of the black hole X-ray binary MAXI J1820+070 (ObsID
1200120106, 4.4 ks). The files are in the `docs/data` folder of the
[nDspec repository](https://github.com/nDspec/nDspec), and are not included in
the pip package, so you will need to clone the repository to get them:

```{code-block} bash
git clone https://github.com/nDspec/nDspec
```

The files we use are:

* `1200120106_rebin.pha`: the time-averaged spectrum.
* `1200120106_rmf.pha` and `1200120106_arf.pha`: the instrument response.
* `lightcurves/`: light curves with 0.03 s time resolution in 42 energy
  channels, plus a reference band light curve
  (`ni1200120106mpu7_sr_reference.lc`), used to calculate the cross spectrum.

```{note}
The data folder is about 250 MB, most of which is the light curves. If you
only want to fit the time-averaged spectrum, you only need the first three
files.
```

### Timing properties of the data

Before fitting, it is useful to look at the timing properties of the
observation, as these guide the choice of the Fourier frequency range of the lag-energy
spectrum later on.
The figure below shows the power spectrum of the 0.5–10 keV reference band, and
the time lag between a hard (2.07–10 keV) and a soft (0.50–0.98 keV) band as a
function of Fourier frequency, where a positive lag means that the hard band
lags behind the soft band.

```{figure} images/ndspec_j1820_timing.png
:width: 650px
:alt: Power spectrum and lag-frequency spectrum of MAXI J1820+070

Top: power spectrum of the 0.5–10 keV reference band, in fractional rms
normalisation with the Poisson noise level subtracted. Bottom: time lag
between the 2.07–10 keV and 0.50–0.98 keV bands; filled points are hard lags,
open points soft lags. The lag axis is logarithmic, except within ±0.1 ms of
zero (shaded).
```

The power spectrum shows broad band noise, with a total fractional rms of about
32%, as is typical of the hard state. Below about 1.8 Hz the lags are positive
(hard lags), decreasing from about 1 s at the lowest frequencies to a few ms.
These are the continuum lags that Reltrans describes with a pivoting power-law.
Between about 2 and 13 Hz the lags become negative, reaching about −3 to −4 ms
at 5–8 Hz: these soft lags are the signature of reverberation from the disk.
Above about 13 Hz the lags are consistent with zero.

The figure was produced with the code below, which uses
[Stingray](https://docs.stingray.science/en/stable/) (installed as a dependency
of nDspec). The light curves are averaged over segments of 2<sup>10</sup> time
bins (30.72 s), and the soft and hard bands are built by summing the light
curves of the individual energy channels:

```python
import glob
import re
import numpy as np
import matplotlib.pyplot as plt
from astropy.io import fits
from stingray import Lightcurve, AveragedPowerspectrum, AveragedCrossspectrum

data_dir = "/path/to/nDspec/docs/data/"
lc_dir = data_dir + "lightcurves/"
dt = 0.03                       #time resolution of the light curves
segment_size = 1024*dt          #2**10 time bins

def load_lc(path):
    #the light curve times are relative to TIMEZERO, while the GTIs are not
    with fits.open(path) as hdul:
        header, data, gti = hdul[1].header, hdul[1].data, hdul["GTI"].data
        time = data["TIME"] + header["TIMEZERO"] + (0.5 - header["TIMEPIXR"])*dt
        return Lightcurve(time, data["RATE"]*dt, dt=dt,
                          gti=np.column_stack([gti["START"], gti["STOP"]]),
                          skip_checks=True)

def load_band(emin, emax):
    #sum the light curves of all channels between emin and emax (keV); each
    #file name contains its range of NICER PI channels, which are 10 eV wide
    total = None
    for path in sorted(glob.glob(lc_dir + "*_sr_*-*.lc")):
        chan_lo, chan_hi = map(int, re.search(r"_sr_(\d+)-(\d+)\.lc", path).groups())
        if chan_lo/100 >= emin and (chan_hi + 1)/100 <= emax:
            lc = load_lc(path)
            total = lc if total is None else total + lc
    return total

reference = load_lc(lc_dir + "ni1200120106mpu7_sr_reference.lc")
soft = load_band(0.5, 1.0)
hard = load_band(2.0, 10.0)

#power spectrum of the reference band, subtracting the Poisson noise level
psd = AveragedPowerspectrum(reference, segment_size=segment_size, norm="frac")
psd = psd.rebin_log(0.1)
poisson_level = 2/np.mean(reference.countrate)
psd_power = psd.power.real - poisson_level

#cross spectrum between the hard and soft bands; a positive lag means the
#hard band lags the soft band
cross = AveragedCrossspectrum(hard, soft, segment_size=segment_size, norm="frac")
cross = cross.rebin_log(0.1)
lag, lag_err = cross.time_lag()

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7, 7.5), sharex=True,
                               gridspec_kw={"height_ratios": [1, 1.2], "hspace": 0.05})
ax1.errorbar(psd.freq, psd.freq*psd_power, yerr=psd.freq*psd.power_err.real,
             fmt="o", ms=3.5, lw=1)
ax1.set_yscale("log")
ax1.set_ylabel(r"$f \times P(f)$  [(rms/mean)$^2$]")
ax1.set_title("MAXI J1820+070, NICER 1200120106 — 0.5–10 keV", fontsize=10)

hard_lag = lag > 0
ax2.axhspan(-1e-4, 1e-4, color="0.93", zorder=0)
ax2.axhline(0, color="0.5", lw=0.8)
ax2.errorbar(cross.freq[hard_lag], lag[hard_lag], yerr=lag_err[hard_lag],
             fmt="o", ms=4, color="C3", lw=1, label="hard lags soft")
ax2.errorbar(cross.freq[~hard_lag], lag[~hard_lag], yerr=lag_err[~hard_lag],
             fmt="o", ms=4, mfc="white", color="C2", lw=1, label="soft lags hard")
ax2.set_xscale("log")
ax2.set_yscale("symlog", linthresh=1e-4, linscale=0.25)
ax2.set_ylim(-1.5e-2, 2.5)
ax2.set_yticks([-1e-2, -1e-3, 0, 1e-3, 1e-2, 1e-1, 1])
ax2.set_ylabel("time lag  [s]")
ax2.set_xlabel("Fourier frequency [Hz]")
ax2.legend(loc="lower left", fontsize=8.5)
plt.show()
```

### Loading Reltrans

First, we set the Reltrans environment variables (see
{ref}`environmentvars`). These must be set before the model is first called,
so we set all of them here, including the reference band (`EMIN_REF` and
`EMAX_REF`), which is only used later for the cross spectrum and must match the
reference band used to compute the data. We also use a single emission-angle
zone, which speeds up the model considerably:

```python
import os
import numpy as np

os.environ["RELTRANS_TABLES"] = "/directory/with/xillver/tables"
os.environ["MU_ZONES"] = "1"
os.environ["ION_ZONES"] = "20"
os.environ["REV_VERB"] = "0"
#reference band, only used when calculating the cross spectrum
os.environ["EMIN_REF"] = "0.5"
os.environ["EMAX_REF"] = "10.0"
```

```{note}
`RMF_SET` and `ARF_SET` are not needed: in this tutorial nDspec folds every
model through the instrument response, so Reltrans never reads a response
itself (see below).
```

We then load the Reltrans library into an nDspec `ModelInterface` with the
`add_library` method, passing the paths to the compiled library and to the
model definition file, and select the model flavour we want to use (see
[Reltrans model flavours](model_flavours.rst)). In this tutorial we use
reltransDCp:

```python
import sys
import ndspec.XspecInterface as XSModels

#change this to wherever you cloned and compiled reltrans
reltrans_dir = os.path.expanduser("~/reltrans")
ext = "dylib" if sys.platform == "darwin" else "so"

model_library = XSModels.ModelInterface()
model_library.add_library(reltrans_dir + "/build/lib/libreltrans." + ext,
                          reltrans_dir + "/xspec/lmodel_reltrans.dat")
model_library.add_models("reltransDCp")
model_library.print_model_info()
```

The model can now be called as `model_library.reltransdcp(energies, params)`,
where `energies` contains the energy bin edges and `params` all the model
parameters, in the order listed in [Reltrans model flavours](model_flavours.rst),
followed by the normalisation.

### Fitting the time-averaged spectrum

To fit the model, we need to wrap it in a function whose arguments are the
energy grid (which nDspec requires to be called `ear`) and the parameters we
might want to fit. Parameters that we never want to vary can be fixed inside
the wrapper. In particular, setting `fmin` and `fmax` to 0 means Reltrans always
returns the time-averaged spectrum, so the timing parameters have no effect:

```python
def ndspec_reltrans(ear, h, a, inc, rin, rout, Gamma, logxi, Afe, logNe, kTe,
                    nH, boost, norm):
    z = 0
    Mass = 10
    fmin, fmax = 0, 0     #fmin = fmax = 0 returns the time-averaged spectrum
    ReIm, phiA, phiAB, g = 0, 0, 0, 0
    RESP = 1
    params = np.array([h, a, inc, rin, rout, z, Gamma, logxi, Afe, logNe, kTe,
                       nH, boost, Mass, fmin, fmax, ReIm, phiA, phiAB, g, RESP,
                       norm])
    return model_library.reltransdcp(ear, params)
```

```{note}
Reltrans already includes line-of-sight absorption through the `nH`
parameter, so there is no need to multiply it by a separate absorption model.
```

Next, we load the data and response (using `data_dir` as defined above) into
an nDspec `FitTimeAvgSpectrum` object and restrict the fit to 0.5–10 keV:

```python
from ndspec.Response import ResponseMatrix
import ndspec.FitTimeAvgSpectrum as fitspec

nicer_matrix = ResponseMatrix(data_dir + "1200120106_rmf.pha")
nicer_matrix.load_arf(data_dir + "1200120106_arf.pha")

spectrum_fit = fitspec.FitTimeAvgSpectrum()
spectrum_fit.set_data(nicer_matrix, data_dir + "1200120106_rebin.pha")
spectrum_fit.ignore_energies(0, 0.5)
spectrum_fit.ignore_energies(10.0, 20.0)
```

We then turn the wrapper into an `lmfit` model, define the starting
parameters and their bounds, and fit:

<!-- CHECK: starting values and which parameters are free -->

```python
from lmfit import Model as LM_Model

reltrans_model = LM_Model(ndspec_reltrans)

start_params = reltrans_model.make_params(
    h=dict(value=10, min=1.5, max=100, vary=True),
    a=dict(value=0.998, min=-0.998, max=0.998, vary=False),
    inc=dict(value=30, min=5, max=80, vary=True),
    rin=dict(value=-1, min=-100, max=-1, vary=False),
    rout=dict(value=1e3, min=500, max=1e5, vary=False),
    Gamma=dict(value=1.6, min=1.4, max=3.4, vary=True),
    logxi=dict(value=3, min=0, max=4.7, vary=True),
    Afe=dict(value=1, min=0.5, max=10, vary=False),
    logNe=dict(value=15, min=15, max=20, vary=False),
    kTe=dict(value=100, min=5, max=500, vary=False),
    nH=dict(value=0.097, min=0.05, max=0.3, vary=False),
    boost=dict(value=1, min=0, max=10, vary=True),
    norm=dict(value=1, min=1e-5, max=1e5, vary=True),
)

spectrum_fit.set_model(reltrans_model, params=start_params)
spectrum_fit.fit_data()
spectrum_fit.plot_model(units="eeunfold")
```

```{note}
Each Reltrans call performs ray-tracing and convolves the resulting transfer
function with the xillver tables, so a fit takes considerably longer than one
with simple phenomenological models. The ray-tracing is cached, so calls that
only change parameters such as `Gamma` or `norm` are faster than those that
change the geometry (e.g. `h`, `a` or `inc`).
```

### Fitting the lag-energy spectrum

We now use the best-fitting time-averaged model as the starting point for a fit
of the lag-energy spectrum in a single Fourier frequency range. This page does
not cover how to compute lags from the light curves; we follow the nDspec
tutorial
[Fitting a two dimensional cross spectrum](https://ndspec.readthedocs.io/en/latest/fit_cross_2d.html),
which computes them from the light curves in `docs/data/lightcurves` with
[Stingray](https://docs.stingray.science/en/stable/), using 0.03 s time
resolution, 5 s segments and a 0.5–10 keV reference band. Below, `lags` and
`lags_err` are the lag-energy spectrum and its error, and `channel_edges` the
energy channel edges, computed as in that tutorial.

<!-- PASSAGE NEEDED: frequency range for the lag spectrum; see the timing
     figure above (soft lags ~4-12 Hz, hard lags < 1.8 Hz) -->

```python
import ndspec.FitCrossSpectrum as fitcross

freq_band = np.array([f_lo, f_hi])    #Fourier frequency range of the lags
dt = 0.03
segment_size = 5
ref_band = [0.5, 10]

lags_fit = fitcross.FitCrossSpectrum()
lags_fit.set_coordinates("lags")
lags_fit.set_product_dependence("energy")
lags_fit.set_data(nicer_matrix, ref_band, channel_edges, lags, lags_err,
                  freq_bins=freq_band, time_res=dt, seg_size=segment_size)
lags_fit.ignore_energies(0, 0.5)
lags_fit.ignore_energies(10.0, channel_edges[-1])
```

When fitting timing products, Reltrans can either fold the cross spectrum
through the instrument response itself (as it does in Xspec, using `RMF_SET`
and `ARF_SET`), or return the unfolded cross spectrum. In nDspec we recommend
the latter, and letting nDspec fold the model through the response, exactly as
for the time-averaged spectrum. This is selected with a negative `ReIm`: for
`ReIm = -1` Reltrans returns the real part of the unfolded cross spectrum, and
for `ReIm = -2` its imaginary part (see
[Reltrans model flavours](model_flavours.rst) for the other options). nDspec
then calculates the lags from the folded cross spectrum.

Reltrans returns the cross spectrum averaged over the Fourier frequency range
between `fmin` and `fmax`. A lag-energy spectrum is likewise an average over a
frequency range chosen in advance, so `fmin` and `fmax` are not free
parameters, but are fixed to the frequency range of the data.

The lags constrain the parameters that control the timing properties of the
model. In this example, we keep the geometry and the spectral parameters fixed
to the values found from the time-averaged spectrum, and fit:

* `phiAB` and `g`, which describe the variability of the power-law photon
  index (Mastroserio et al. 2021);
* `boost`, which sets the strength of the reverberation lags relative to the
  continuum lags.

The lags only depend on the ratio between the model components, and not on
the overall normalisation, so `norm` is kept fixed. The black hole mass sets the
light-crossing time, and therefore the reverberation lag amplitude, so unlike
for the time-averaged spectrum it now matters; here we keep it fixed.

We write a wrapper with the same parameter names as for the time-averaged
spectrum, plus the timing parameters, which returns the complex cross
spectrum. nDspec evaluates cross spectrum models over a grid of Fourier
frequencies, and expects an array of shape (frequencies, energies); since
Reltrans has already averaged over the frequency range of the data, the same
cross spectrum is used at every frequency:

```python
def ndspec_reltrans_lags(ear, freqs, h, a, inc, rin, rout, Gamma, logxi, Afe,
                         logNe, kTe, nH, boost, phiA, phiAB, g, norm):
    z = 0
    Mass = 10
    fmin, fmax = freq_band
    RESP = 1     #not used when Reltrans does not fold the response
    params = np.array([h, a, inc, rin, rout, z, Gamma, logxi, Afe, logNe, kTe,
                       nH, boost, Mass, fmin, fmax, -1, phiA, phiAB, g, RESP,
                       norm])
    real = model_library.reltransdcp(ear, params)    #ReIm = -1
    params[16] = -2
    imag = model_library.reltransdcp(ear, params)    #ReIm = -2
    return np.tile(real + 1j*imag, (len(freqs), 1))
```

We then start from the time-averaged best fit, with all parameters fixed, free
the timing parameters, and pass the model to nDspec as a `"cross"` model, since
Reltrans already returns the cross spectrum:

```python
lag_model = LM_Model(ndspec_reltrans_lags, independent_vars=["ear", "freqs"])

best = spectrum_fit.model_params
lag_params = lag_model.make_params(
    **{name: dict(value=par.value, min=par.min, max=par.max, vary=False)
       for name, par in best.items()},
    phiA=dict(value=0, min=-np.pi, max=np.pi, vary=False),
    phiAB=dict(value=0, min=-np.pi, max=np.pi, vary=True),
    g=dict(value=0.1, min=0, max=0.5, vary=True),
)
lag_params["boost"].vary = True

lags_fit.set_model(lag_model, model_type="cross")
lags_fit.set_params(lag_params)
lags_fit.fit_data()
lags_fit.plot_model()
```

```{note}
Photon energies are never reconstructed perfectly, so the reference band
contains some photons from outside its nominal energy range and misses some
from inside it. This introduces a small phase offset in the cross spectrum
(see appendix E of
[Mastroserio et al. 2018](https://ui.adsabs.harvard.edu/abs/2018MNRAS.475.4027M/abstract)),
which can leave energy-dependent residuals, particularly at soft X-ray
energies. Reltrans accounts for this offset with the `phiA` parameter, which
can be freed if needed. nDspec offers the same correction with its
`renorm_phases` method; the two are degenerate, so they should not be used
together, and for now we recommend using `phiA`.
```

```{note}
The parameter uncertainties returned by `lmfit` are not reliable for models as
complex as Reltrans, and should not be used in publications. For parameter
errors, use Bayesian sampling as described in the
[nDspec documentation](https://ndspec.readthedocs.io/en/latest/).
```
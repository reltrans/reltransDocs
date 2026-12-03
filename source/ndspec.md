---
file_format: mystnb
kernelspec:
  name: python3
---

# Quickstart

When fitting with reltrans, we recommend using the nDspec library.
[nDspec](https://ndspec.readthedocs.io/en/latest/) is a Python library for
modelling spectral, timing and spectral-timing X-ray data. Through the
**pyreltrans** Python bindings, reltrans can be used as an nDspec model, which
makes it possible to fit time-averaged spectra and spectral-timing products,
such as lag-energy spectra, without going through Xspec.

This page is a quickstart: it shows how to run a reltrans model from Python,
turn it into an nDspec model, and fit it to a spectrum simulated from the
model itself. The data analysis tutorials then apply the same approach to real
data:

* [Fitting time-averaged spectra with nDspec](ndspec_spectra.md)
* [Fitting lag-energy spectra with nDspec](ndspec_timing.md)

For details on the ndspec fitting classes, response handling and Bayesian 
sampling, see the
[nDspec documentation](https://ndspec.readthedocs.io/en/latest/).

## Installation

First compile reltrans and set the `RELTRANS_TABLES` environment variable, as
described in the [installation instructions](installation.rst). Then build the
Python bindings and install them into your Python environment, from the
reltrans repository as described in the [python instructions](python.rst)

nDspec can be installed from pip:

```bash
pip install ndspec
```

If you want to use features that are still in development, follow the
[nDspec installation instructions](https://ndspec.readthedocs.io/en/latest/)
to install it from the repository instead.

Finally, this page simulates data for NICER. The NICER response files used by
the reltrans test suite can be downloaded into `cache/instrument-files` with:

```bash
make instrument-files
```

## Running a reltrans model

reltrans reads its environment variables (see {ref}`environmentvars`) when the
model is first called, so they must be set before then. Here we use a single
emission-angle zone, which speeds up the model considerably:

```{code-cell} python
import os
import numpy as np

os.environ["MU_ZONES"] = "1"
os.environ["ION_ZONES"] = "20"
os.environ["REV_VERB"] = "0"
```

We then load the reltrans library with pyreltrans. Each model flavour (see
[reltrans model flavours](model_flavours.rst)) has its own parameter class
and method; in this tutorial we use reltransDCp, whose default parameters are 
stored in a `DCP_Parameters` object. Any parameter that is not given takes its 
default value:

```{code-cell} python
import pyreltrans

rt = pyreltrans.Reltrans()

params = pyreltrans.DCP_Parameters(h=6.0, a=0.998, inc=30.0, gamma=1.7,
                                   logxi=3.0, mass=10.0)
print(params)
```

The model is then evaluated over a grid of energy bin edges, in keV:

```{code-cell} python
energy = np.geomspace(0.1, 20.0, 501)
spectrum = rt.dcp(energy, params)
```

As in Xspec, the output contains one value per energy bin (photons/cm²/s in
each bin), for a normalisation of 1. pyreltrans does not include the
normalisation, so it has to be applied separately. The parameters `flo_hz` and
`fhi_hz` both default to 0, in which case reltrans returns the time-averaged
spectrum.

```{note}
The other flavours are called in the same way, with `PL_Parameters` and
`rt.pl`, `Dbl_Parameters` and `rt.dbl_lamp`, and `rtdist_Parameters` and
`rt.rtdist`.
```

## Turning reltrans into an nDspec model

nDspec fits [lmfit](https://lmfit.github.io/lmfit-py/) models, built from a
function whose first argument is the energy grid (which nDspec requires to be
called `ear`), followed by the parameters that can be fitted. nDspec expects
the model in photons/cm²/s/keV, so we divide the reltrans output by the width
of each energy bin and multiply it by the normalisation. Parameters that are
not arguments of the function are fixed to the values given inside it:

```{code-cell} python
from lmfit import Model as LM_Model

def ndspec_reltrans(ear, h, inc, gamma, logxi, norm):
    params = pyreltrans.DCP_Parameters(h=h, a=0.998, inc=inc, gamma=gamma,
                                       logxi=logxi, mass=10.0)
    return norm*rt.dcp(ear, params)/np.diff(ear)

reltrans_model = LM_Model(ndspec_reltrans)
```

## Simulating a spectrum

To have data to fit, we simulate a NICER spectrum from this model. We load the
NICER response into an nDspec `ResponseMatrix`, choose the parameter values to
simulate, and use nDspec's `simulate_time_averaged`, which folds the model
through the response and draws Poisson-distributed counts in each channel:

<!-- CHECK: norm = 1 and a 1 ks exposure give a sensible number of counts -->

```{code-cell} python
from ndspec.Response import ResponseMatrix
from ndspec.Simulator import simulate_time_averaged
print(os.getcwd())
inst_dir = "../cache/reltrans/cache/instrument-files/"   #in the reltrans repository
nicer = ResponseMatrix(inst_dir + "nicer-rmf6s-teamonly-array50.rmf")
nicer.load_arf(inst_dir + "nicer-consim135p-teamonly-array50.arf")

true_params = reltrans_model.make_params(h=6.0, inc=30.0, gamma=1.7,
                                         logxi=3.0, norm=1.0)

np.random.seed(42)
exposure = 1e3     #seconds
counts = simulate_time_averaged(nicer, reltrans_model, true_params,
                                exposure_time=exposure)

np.savetxt("reltrans_simulated.txt", np.column_stack([nicer.chans, counts]),
           fmt="%d", header="CHANNEL COUNTS")
```

`reltrans_simulated.txt` now contains the number of counts in each NICER
channel, in the same form as you might export a spectrum from another
program.

## Fitting the simulated spectrum

nDspec reads spectra from OGIP-formatted FITS files, so we first write the
counts to a minimal spectrum file with astropy, and then load it together with
the response into an nDspec `FitTimeAvgSpectrum` object. As the spectrum is not
grouped, many channels contain few counts, so we fit with the Cash statistic
rather than chi-squared, and restrict the fit to 0.5–10 keV:

```{code-cell} python
from astropy.io import fits
import ndspec.FitTimeAvgSpectrum as fitspec

channels, counts = np.loadtxt("reltrans_simulated.txt", dtype=int, unpack=True)

spectrum_hdu = fits.BinTableHDU.from_columns(
    [fits.Column(name="CHANNEL", format="J", array=channels),
     fits.Column(name="COUNTS", format="J", array=counts)],
    name="SPECTRUM")
spectrum_hdu.header.update(EXPOSURE=exposure, BACKSCAL=1.0, POISSERR=True,
                           TELESCOP="NICER", INSTRUME="XTI",
                           HDUCLASS="OGIP", HDUCLAS1="SPECTRUM")
fits.HDUList([fits.PrimaryHDU(), spectrum_hdu]).writeto(
    "reltrans_simulated.pha", overwrite=True)

spectrum_fit = fitspec.FitTimeAvgSpectrum(likelihood="cstat")
spectrum_fit.set_data(nicer, "reltrans_simulated.pha")
spectrum_fit.ignore_energies(0, 0.5)
spectrum_fit.ignore_energies(10.0, 20.0)
```

We then set starting values away from the simulated ones, fit, and plot the
result:

```{code-cell} python
start_params = reltrans_model.make_params(
    h=dict(value=10, min=1.5, max=100),
    inc=dict(value=45, min=5, max=80),
    gamma=dict(value=2.0, min=1.4, max=3.4),
    logxi=dict(value=2.5, min=0, max=4.7),
    norm=dict(value=0.5, min=1e-3, max=1e3),
)

spectrum_fit.set_model(reltrans_model, params=start_params)
spectrum_fit.fit_data()
spectrum_fit.plot_model(units="eeunfold")
```

The best-fitting parameters should be close to the simulated values in
`true_params`.


```{note}
The parameter uncertainties returned by `lmfit` are not reliable for models as
complex as reltrans, and should not be used in publications. For parameter
errors, use Bayesian sampling as described in the
[nDspec documentation](https://ndspec.readthedocs.io/en/latest/).
```
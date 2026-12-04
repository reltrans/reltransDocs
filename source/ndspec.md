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
turn it into an nDspec model, and fit it to a spectrum and a lag-energy
spectrum simulated from the model itself. The data analysis tutorials then apply the same approach to real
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

Finally, the data on this page are simulated for NICER. The NICER response
files used by the reltrans test suite can be downloaded into
`cache/instrument-files` with:

```bash
make instrument-files
```

## Running a reltrans model

reltrans reads its environment variables (see {ref}`environmentvars`) when the
model is first called, so they must be set before then. Here we only need to
set the reference band used for the cross spectrum (`EMIN_REF` and
`EMAX_REF`), which we use for the lag-energy spectrum at the end of this page;
the other variables keep their default values:

```{code-cell} python
import os
import numpy as np

os.environ["EMIN_REF"] = "0.5"
os.environ["EMAX_REF"] = "10.0"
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

## Loading the simulated data

```{code-cell} python
:tags: [hide-input, remove-stdout, remove-stderr]
import simulate_quickstart
simulate_quickstart.main()
```

The data on this page were simulated from the reltrans model above, and are
stored in the `source/data` folder of the documentation repository:

* `quickstart_spectrum.pha`: a 1 ks NICER spectrum, in the standard (OGIP)
  format for X-ray spectra.
* `quickstart_lags.txt`: a NICER lag-energy spectrum between 4 and 12 Hz, as a
  text file with the edges of each energy channel, the lag and its error.

They were produced with the script `source/data/simulate_quickstart.py`, which
uses the same model wrappers as this page. The simulated parameters are
stored in the header of each file, as `TRUE_` keywords.

We first load the NICER response into an nDspec `ResponseMatrix`:

```{code-cell} python
from ndspec.Response import ResponseMatrix

inst_dir = "../cache/reltrans/cache/instrument-files/"   #in the reltrans repository
nicer = ResponseMatrix(inst_dir + "nicer-rmf6s-teamonly-array50.rmf")
nicer.load_arf(inst_dir + "nicer-consim135p-teamonly-array50.arf")
```

## Fitting the simulated spectrum

We load the spectrum together with the response into an nDspec
`FitTimeAvgSpectrum` object. As the spectrum is not grouped, many channels
contain few counts, so we fit with the Cash statistic rather than chi-squared,
and restrict the fit to 0.5–10 keV:

```{code-cell} python
import ndspec.FitTimeAvgSpectrum as fitspec

spectrum_fit = fitspec.FitTimeAvgSpectrum(likelihood="cstat")
spectrum_fit.set_data(nicer, "data/quickstart_spectrum.pha")
spectrum_fit.ignore_energies(0, 0.5)
spectrum_fit.ignore_energies(10.0, 20.0)
```

We then set starting values close to the simulated ones, fit, and plot the
result. reltrans has a complex parameter space, with many local minima, so in
practice fits should always be started reasonably close to a good solution
(for example, from a previous fit, or after exploring the parameters by hand):

```{code-cell} python
start_params = reltrans_model.make_params(
    h=dict(value=6.3, min=1.5, max=100),
    inc=dict(value=31, min=5, max=80),
    gamma=dict(value=1.72, min=1.4, max=3.4),
    logxi=dict(value=2.95, min=0, max=4.7),
    norm=dict(value=0.97, min=1e-3, max=1e3),
)

spectrum_fit.set_model(reltrans_model, params=start_params)
spectrum_fit.fit_data()
spectrum_fit.plot_model(units="eeunfold", model_kwargs=dict(color="C1", zorder=3))
```

The best-fitting parameters are close to the simulated values stored in the
header of `quickstart_spectrum.pha`:

```{code-cell} python
:tags: [hide-input]
from astropy.io import fits
from IPython.display import HTML, display

def compare_params(true_params, fit_params):
    #an HTML table, styled like the other tables in the documentation
    rows = "".join(f"<tr><td><code>{name}</code></td><td>{true_params[name]:g}</td>"
                   f"<td>{fit_params[name].value:.3g}</td></tr>"
                   for name in fit_params if fit_params[name].vary)
    display(HTML('<table class="docutils align-default"><thead><tr>'
                 "<th>Parameter</th><th>Simulated</th><th>Best fit</th>"
                 f"</tr></thead><tbody>{rows}</tbody></table>"))

header = fits.getheader("data/quickstart_spectrum.pha", "SPECTRUM")
true_spectrum = {key[5:].lower(): header[key] for key in header
                 if key.startswith("TRUE_")}
compare_params(true_spectrum, spectrum_fit.model_params)
```

## Fitting a lag-energy spectrum

reltrans also calculates the cross spectrum between each energy and the
reference band, averaged over the Fourier frequency range between `flo_hz`
and `fhi_hz`. To fit a lag-energy spectrum, we fix these to the frequency range
of the data, and set `re_im` to -1 and -2 to obtain the real and imaginary
parts of the cross spectrum. With these negative values, reltrans does not fold
the cross spectrum through the instrument response, so that nDspec can fold it
and calculate the lags from it, just as for the time-averaged spectrum.

nDspec evaluates cross spectrum models on a grid of Fourier frequencies, and
expects an array of shape (frequencies, energies), which it then averages over
the frequency range of the data. Since reltrans has already averaged over this
range, we use its cross spectrum at every grid frequency inside the range. The
reasons for these choices are explained in more detail in
[Fitting lag-energy spectra with nDspec](ndspec_timing.md):

```{code-cell} python
freq_band = np.array([4.0, 12.0])   #Hz

def ndspec_reltrans_lags(ear, freqs, h, inc, gamma, logxi, del_ab, g, norm):
    params = pyreltrans.DCP_Parameters(h=h, a=0.998, inc=inc, gamma=gamma,
                                       logxi=logxi, mass=10.0,
                                       flo_hz=freq_band[0], fhi_hz=freq_band[1],
                                       del_ab=del_ab, g=g)
    params.re_im = -1
    real = rt.dcp(ear, params)
    params.re_im = -2
    imag = rt.dcp(ear, params)

    cross = np.zeros((len(freqs), len(ear) - 1), dtype=complex)
    in_band = (freqs >= freq_band[0]) & (freqs <= freq_band[1])
    cross[in_band] = norm*(real + 1j*imag)/np.diff(ear)
    return cross

lag_model = LM_Model(ndspec_reltrans_lags, independent_vars=["ear", "freqs"])
```

We load the lag-energy spectrum into an nDspec `FitCrossSpectrum` object,
together with the response, the 0.5–10 keV reference band, the edges of the
energy channels, and the frequency range of the data. The time resolution and
segment size set the grid of Fourier frequencies on which nDspec evaluates the
model. The channels cover the whole response, so the top edge is taken from
the response itself, to make sure the two match exactly:

```{code-cell} python
import ndspec.FitCrossSpectrum as fitcross

e_lo, e_hi, lags, lags_err = np.loadtxt("data/quickstart_lags.txt", unpack=True)
channel_edges = np.append(e_lo, nicer.emax[-1])

lags_fit = fitcross.FitCrossSpectrum()
lags_fit.set_coordinates("lags")
lags_fit.set_product_dependence("energy")
lags_fit.set_data(nicer, [0.5, 10], channel_edges, lags, lags_err,
                  freq_bins=freq_band, time_res=0.03, seg_size=5)
lags_fit.ignore_energies(0, 0.5)
lags_fit.ignore_energies(10.0, channel_edges[-1])
```

Finally, we start from the best fit to the time-averaged spectrum, keeping
those parameters fixed, and fit the timing parameters `del_ab` and `g`, which
describe the variability of the power-law photon index, starting close to
their simulated values. Since reltrans already
returns the cross spectrum, we pass the model to nDspec as a `"cross"` model:

```{code-cell} python
best = spectrum_fit.model_params
lag_params = lag_model.make_params(
    **{name: dict(value=par.value, vary=False) for name, par in best.items()},
    del_ab=dict(value=0.4, min=-np.pi, max=np.pi),
    g=dict(value=0.06, min=0, max=0.5),
)

lags_fit.set_model(lag_model, model_type="cross")
lags_fit.set_params(lag_params)
lags_fit.fit_data()
lags_fit.plot_model(model_kwargs=dict(color="C1", zorder=3))
```

The best-fitting `del_ab` and `g` are close to the simulated values in the
header of `quickstart_lags.txt`, within their (large) uncertainties:

```{code-cell} python
:tags: [hide-input]
with open("data/quickstart_lags.txt") as lag_file:
    true_lags = {line[7:].split("=")[0].strip().lower(): float(line.split("=")[1])
                 for line in lag_file if line.startswith("# TRUE_")}
compare_params(true_lags, lags_fit.model_params)
```


```{note}
The parameter uncertainties returned by `lmfit` are not reliable for models as
complex as reltrans, and should not be used in publications. For parameter
errors, use Bayesian sampling as described in the
[nDspec documentation](https://ndspec.readthedocs.io/en/latest/).
```
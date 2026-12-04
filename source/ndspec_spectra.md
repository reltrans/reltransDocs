---
file_format: mystnb
kernelspec:
  name: python3
---

# Fitting time-averaged spectra with nDspec

This tutorial fits reltrans to the time-averaged spectrum of a real
observation with nDspec. It builds on the
[nDspec quickstart](ndspec.md), which shows how to install pyreltrans and
nDspec and how to turn reltrans into an nDspec model.

## Example data

This tutorial uses the example data distributed with the nDspec repository: a
NICER observation of the black hole X-ray binary MAXI J1820+070 (ObsID
1200120106, 4.4 ks). The files are in the `docs/data` folder of the
[nDspec repository](https://github.com/nDspec/nDspec), and are not included in
the pip package, so you will need to clone the repository to get them:

```bash
git clone https://github.com/nDspec/nDspec
```

The files we use are:

* `1200120106_rebin.pha`: the time-averaged spectrum.
* `1200120106_rmf.pha` and `1200120106_arf.pha`: the instrument response.

The same observation is used in
[Fitting lag-energy spectra with nDspec](ndspec_timing.md).

## Loading reltrans

Different to in the quickstart, we use the default reltrans environment variables 
(see {ref}`environmentvars`) as we're only fitting the time-averaged spectrum, 
and load the library with pyreltrans. 

```{code-cell} python
import os
import numpy as np
import pyreltrans

rt = pyreltrans.Reltrans()
```

## Defining the model

We use reltransDCp, and write a wrapper whose arguments are the energy grid
`ear` and every parameter we might want to fit, using the parameter names of
`pyreltrans.DCP_Parameters`. The remaining parameters are fixed inside the
wrapper. The black hole mass does not affect the time-averaged spectrum, but
we set it to a value appropriate for an X-ray binary, so the same wrapper can
be reused for the timing analysis:

```{code-cell} python
from lmfit import Model as LM_Model

def ndspec_reltrans(ear, h, a, inc, rin, rout, gamma, logxi, afe, lognep, kte,
                    nh, boost, norm):
    params = pyreltrans.DCP_Parameters(h=h, a=a, inc=inc, rin=rin, rout=rout,
                                       gamma=gamma, logxi=logxi, afe=afe,
                                       lognep=lognep, kte=kte, nh=nh,
                                       boost=boost, mass=10.0)
    return norm*rt.dcp(ear, params)/np.diff(ear)

reltrans_model = LM_Model(ndspec_reltrans)
```

```{note}
reltrans already includes line-of-sight absorption through the `nh`
parameter, so there is no need to multiply it by a separate absorption model.
```

## Loading the data

Next, we load the data and response into an nDspec `FitTimeAvgSpectrum`
object and restrict the fit to 0.5–10 keV:

```{code-cell} python
from ndspec.Response import ResponseMatrix
import ndspec.FitTimeAvgSpectrum as fitspec

data_dir = "../cache/ndspec/docs/data/" # "/path/to/your/nDspec/docs/data/"

nicer_matrix = ResponseMatrix(data_dir + "1200120106_rmf.pha")
nicer_matrix.load_arf(data_dir + "1200120106_arf.pha")

spectrum_fit = fitspec.FitTimeAvgSpectrum()
spectrum_fit.set_data(nicer_matrix, data_dir + "1200120106_rebin.pha")
spectrum_fit.ignore_energies(0, 0.5)
spectrum_fit.ignore_energies(10.0, 20.0)
```

## Fitting the spectrum

We then define the starting parameters and their bounds, and fit:

```{code-cell} python
start_params = reltrans_model.make_params(
    h=dict(value=10, min=1.5, max=100, vary=True),
    a=dict(value=0.998, min=-0.998, max=0.998, vary=False),
    inc=dict(value=30, min=5, max=80, vary=True),
    rin=dict(value=-1, min=-100, max=-1, vary=False),
    rout=dict(value=1e3, min=500, max=1e5, vary=False),
    gamma=dict(value=1.6, min=1.4, max=3.4, vary=True),
    logxi=dict(value=3, min=0, max=4.7, vary=True),
    afe=dict(value=1, min=0.5, max=10, vary=False),
    lognep=dict(value=15, min=15, max=20, vary=False),
    kte=dict(value=100, min=5, max=500, vary=False),
    nh=dict(value=0.097, min=0.05, max=0.3, vary=False),
    boost=dict(value=1, min=0, max=10, vary=True),
    norm=dict(value=1, min=1e-5, max=1e5, vary=True),
)

spectrum_fit.set_model(reltrans_model, params=start_params)
spectrum_fit.fit_data()
spectrum_fit.plot_model(units="eeunfold")
```

```{warning}
This obviously may not be the actual best fit of the model to the data: in this case, there is actually additional components such as the disk that we aren't modelling.
```

```{note}
The parameter uncertainties returned by `lmfit` are not reliable for models as
complex as reltrans, and should not be used in publications. For parameter
errors, use Bayesian sampling as described in the
[nDspec documentation](https://ndspec.readthedocs.io/en/latest/).
```
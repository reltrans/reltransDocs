# About

## Quickstart

- [Installation Guide](install)

For using the model outside of a fitting tool:

- [Fortran Quickstart][quickstart-fortran]

- [Python Quickstart][quickstart-python]

- [Simulation Quickstart][quickstart-simulation].

For fitting the Reltrans spectral and lag model to observational data:

- [nDspec Quickstart][quickstart-ndspec] (Recommended!).

- For using Reltrans with **XSPEC**, see the [XSPEC Quickstart][quickstart-xspec].

## Features

Reltrans is a fully general relativistic spectral model. It uses:

- [kerrz][kerrz] (Baker, Nekrasov, Ingram, in prep.) for calculating the
  emissivity profiles, impulse response, and transfer functions using general
  relativistic ray-tracing.

- [XILLVER][xillver] (Garcia et al. 2010, 2013) for the rest-frame reflection spectra.

The model accounts for multiple sources of lags self-consistently. Light-travel
time lags from the corona to the disk are included naturally from the
relativistic ray-tracing. Continuum lags driven by the variability of the
corona are implemented through a pivoting power-law. Finally, the model
accounts self-consistently for lags driven by changes in the reflection
spectrum, which themselves are driven by variability in the power-law: in
particular, the model computes the ionization changes in the disk due to
changes in the corona luminosity, and the changes in the reflection spectrum
due to the changes in the coronal photon index.

Reltrans is indended to be used as a standalone library or with spectral
fitting tools.

## Reporting issues

If you find any issues with the code, we encourage you to contact the developers by opening an issue on the Github `issues <https://github.com/reltrans/reltrans/issues>`_ page.


[kerrz]: https://cosroe.com/kerrz
[xillver]: https://sites.srl.caltech.edu/~javier/xillver/
[quickstart-xspec]: ""
[quickstart-fortran]: ""
[quickstart-python]: ""
[quickstart-ndspec]: ""
[quickstart-simulation]: ""

# About

## Quickstart

- {doc}`Installation Guide <install>`

For using the model outside of a fitting tool:

- {doc}`Fortran Quickstart <quickstart-fortran>`

- {doc}`Python Quickstart <pyreltrans>`

- {doc}`Simulation Quickstart <pyreltrans_simulations>`

For fitting the Reltrans spectral and lag model to observational data:

- {doc}`nDspec Quickstart <ndspec>` (Recommended!)

  - {doc}`nDspec Time-Averaged Quickstart <ndspec_spectra>`

  - {doc}`nDspec Time-Lag Quickstart <ndspec_timing>`

- For using Reltrans with **XSPEC**, see the {doc}`XSPEC Quickstart <xspec_quickstart>`

## Features

Reltrans is a fully general relativistic spectral model. It uses:

- [kerrz][kerrz] (Baker, Nekrasov, Ingram, in prep.) for calculating the disc
  emissivity profiles, impulse responses, and transfer functions using general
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

If you find any issues with the code, we encourage you to contact the
developers by opening an issue on our [GitHub
issues](https://github.com/reltrans/reltrans/issues) page.


[kerrz]: https://cosroe.com/kerrz
[xillver]: https://sites.srl.caltech.edu/~javier/xillver/
[quickstart-xspec]: ""
[quickstart-fortran]: ""
[quickstart-python]: ""
[quickstart-ndspec]: ""
[quickstart-simulation]: ""

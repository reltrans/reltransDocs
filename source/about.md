# About

Reltrans is an X-ray reverberation mapping model that accounts for the effects
of spacetime curvature near the black hole. It is designed to be applicable to
both active galactic nuclei (AGN) and black hole X-ray binaries (BHXRB). It can
be used to model both time averaged spectra, and energy-dependent cross
spectra. Depending on the model flavour, the model can be used to characterize
accretion flows and to estimate black hole mass, spin, and source distance.

Reltrans supports Linux and MacOS, and is open source under the MIT license.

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

## Getting help and reporting issues

If you find any issues with the code, we encourage you to contact the
developers by opening an issue on our [GitHub
issues](https://github.com/reltrans/reltrans/issues) page. If you need help,
please do the same thing, or send one of us an email!


[kerrz]: https://cosroe.com/kerrz
[xillver]: https://sites.srl.caltech.edu/~javier/xillver/
[quickstart-xspec]: ""
[quickstart-fortran]: ""
[quickstart-python]: ""
[quickstart-ndspec]: ""
[quickstart-simulation]: ""

## Citing Reltrans

If you use Reltrans in your work, we ask that you cite the relevant Reltrans
papers. See {doc}`Citing Reltrans <citing>` for more information.

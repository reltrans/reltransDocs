# Reltrans model flavours

**Reltrans** is not just a single model, but is a library of different model
flavours that have slightly different physics. This page lists all the
available models, briefly describes their differences, and lists their input
parameters.

## Models

> **Note:** reltrans is a library of spectral timing models which means that all variants of the model include parameters related to which spectral timing product the model returns (and these parameters should always be frozen). These include:
>
> - **fmin** and **fmax**: these two parameters define the frequency range of the cross-spectrum to be evaluated. Setting either of these values to 0 will cause the model to always return the time-averaged spectrum.
> - **ReIm**: this parameter flags the model to output different timing products or components of the cross-spectrum.
>   - 0: The time-averaged spectrum.
>   - ±1: Real part of the cross spectrum.
>   - ±2: Imaginary part of the cross spectrum.
>   - ±3: Modulus of the cross spectrum.
>   - ±4: Lag-energy spectrum.
>   - ±5: Modulus of the folded cross spectrum.
>   - ±6: Lag-energy spectrum calculated from the folded cross spectrum.
>
> Positive (negative) ReIm means that the reference band is calculated with (without) accounting for instrument response files. The difference between the two is only in the zero point of the time lag (and therefore in the relative normalisation of the real and imaginary parts of the cross spectrum).

> **A note about the norm parameter:** XSPEC always introduces a multiplicative norm parameter to all models. For calculations of the time lags (`ReIm=±4`, `ReIm=±6`), this norm parameter must be frozen to unity.

### reltransDCp

reltransDCp can be considered the "default" version of the latest reltrans
release. It assumes that the disk is illuminated by an nthcomp spectrum with electron
temperature kTe, and the disk density is a parameter. This means that it uses the
xillverDCp tables.

<details>
<summary>Parameters</summary>

| Parameter number | Name  | Description |
|------------------|-------|-------------|
| 1  | h      | Height of the corona from the black hole |
| 2  | a      | Spin |
| 3  | inc    | Inclination |
| 4  | rin    | Inner radius of the disk |
| 5  | rout   | Outer radius of the disk |
| 6  | z      | Redshift |
| 7  | Gamma  | Slope |
| 8  | logxi  | Ionisation |
| 9  | Afe    | Iron abundance |
| 10 | logne  | Disk density |
| 11 | kTe    | Electron temperature of the corona |
| 12 | Nh     | Galactic absorption |
| 13 | boost  | Reflection spectrum normalisation |
| 14 | Mass   | Mass of the black hole |
| 15 | fmin   | Minimum frequency of cross spectrum |
| 16 | fmax   | Maximum frequency of cross spectrum |
| 17 | ReIm   | Flag for outputs |
| 18 | phiA   | Phase shift of the reference band |
| 19 | phiAB  | Phase difference between the pivoting and normalisation of the illuminating variability |
| 20 | g      | Ratio of the normalisation between the pivoting and normalisation of the illuminating variability |
| 21 | RESP   | The number of the instrument response being used |
</details>

---


### reltransPL

reltransPL is identical to reltransDCp except that it assumes that the disk is
illuminated by an exponentially cut-off powerlaw spectrum, and the disk density
is hardwired to $10^{15}~\text{cm}^{-3}$. This means that it uses the xillver tables.

<details>
<summary>Parameters</summary>

| Parameter number | Name  | Description |
|------------------|-------|-------------|
| 1  | h      | Height of the corona from the black hole |
| 2  | a      | Spin |
| 3  | inc    | Inclination |
| 4  | rin    | Inner radius of the disk |
| 5  | rout   | Outer radius of the disk |
| 6  | z      | Redshift |
| 7  | Gamma  | Slope |
| 8  | logxi  | Ionisation |
| 9  | Afe    | Iron abundance |
| 10 | Ecut   | Observed exponential cut off energy |
| 11 | nH     | Galactic absorption |
| 12 | boost  | Reflection spectrum normalisation |
| 13 | Mass   | Mass of the black hole |
| 14 | fmin   | Minimum frequency of cross spectrum |
| 15 | fmax   | Maximum frequency of cross spectrum |
| 16 | ReIm   | Flag for outputs |
| 17 | phiA   | Phase shift of the reference band |
| 18 | phiAB  | Phase difference between the pivoting and normalisation of the illuminating variability |
| 19 | g      | Ratio of the normalisation between the pivoting and normalisation of the illuminating variability |
| 20 | RESP   | The number of instrument responses used |
</details>

---

### reltransDbl

reltransDbl is identical to reltransDCp except that it assumes that there are
2 illuminating sources.

<details>
<summary>Parameters</summary>

| Parameter number | Name    | Description |
|------------------|---------|-------------|
| 1  | h1      | Height of the first corona from the black hole |
| 2  | h2      | Height of the second corona from the black hole |
| 3  | a       | Spin |
| 4  | inc     | Inclination |
| 5  | rin     | Inner radius of the disk |
| 6  | rout    | Outer radius of the disk |
| 7  | z       | Redshift |
| 8  | Gamma   | Slope |
| 9  | logxi   | Ionisation |
| 10 | Afe     | Iron abundance |
| 11 | logNe   | Disk density |
| 12 | kTe     | Electron temperature of the corona |
| 13 | eta_0   | Time-averaged normalization ratio C1/C2 between the two lampposts; sets continuum cutoff and disk ionization |
| 14 | eta     | Fourier frequency dependent normalization ratio C1(νc)/C2(νc) |
| 15 | beta_p  | Propagation speed delay between the two lampposts if they are coherent (0 if incoherent) |
| 16 | nH      | Galactic absorption |
| 17 | boost   | Reflection spectrum normalisation |
| 18 | Mass    | Mass of the black hole |
| 19 | fmin    | Minimum frequency of cross spectrum |
| 20 | fmax    | Maximum frequency of cross spectrum |
| 21 | ReIm    | Flag for outputs |
| 22 | phiA    | Phase shift of the reference band of the bottom lamppost |
| 23 | phiAB1  | Phase difference between the pivoting and normalisation of the illuminating variability for the bottom lamppost |
| 24 | g1      | Ratio of the normalisation between the pivoting and normalisation of the illuminating variability of the bottom lamppost |
| 25 | phiAB2  | Phase difference between the pivoting and normalisation of the illuminating variability for the top lamppost |
| 26 | g2      | Ratio of the normalisation between the pivoting and normalisation of the illuminating variability of the top lamppost |
| 27 | RESP    | The number of instrument responses used |
</details>

---

### rtdist

rtdist is a variant of reltransDCp. It self-consistently calculates the disk
ionisation by calculating the geometric relationship between the observer,
source of illuminating spectrum and the disk, thus logxi is not a parameter
of this model flavour, since it has been replaced by the distance between
the observer and the source. It also features a change to the previous boost
normalisation factor for the reflection spectrum. The source is no longer
assumed to be isotropic. Instead, the angular dependence is specified by the
parameters b1, b2 and qboost (referred to as boost but defined differently
from other reltrans flavours). b1 and b2 are linear and quadratic coefficients
of the $\mu = \cos(\theta)$ dependence and qboost skews the relation where
$q_\text{boost} = I(\mu=-1)/I(\mu=1)$. The disk scale height also has become
a free parameter.

For a comprehensive explanation of the model, please see the model paper:
<https://ui.adsabs.harvard.edu/abs/2022MNRAS.509..619I/abstract>

> **IMPORTANT!**
>
> If you are using rtdist in reltrans, the xspec norm parameter must be frozen
> to 1 as Anorm replaces xspec norm's function.
>
> - For the DC component, the xspec norm parameter must be frozen to norm=1.
> - For the lag spectrum, the xspec norm parameter must (as usual) be frozen to norm=1.
> - For the Re/Im/amp spectra, the xspec norm becomes the average power in that
>   frequency range in squared fractional rms units (this is the case if the
>   data really is the cross-spectrum and not the complex covariance).
>
> The reason for this is that Anorm is A0 from the RELTRANS 2.0 paper.
> Previously, A0 was input as the norm parameter of the DC component. Now we
> need A0 for all calls because we use it to calculate logxi(r). It is
> therefore its own model parameter. The model therefore already multiplies
> the DC component by Anorm and the AC components by Anorm² before sending
> them to xspec.

> **Note:** $h/r > 0$ is currently not used in the calculation of $\mu_e$ and $\mu_i$.
> These are the cosines of the angles between the incident/emitted ray and the z-axis,
> NOT the disc normal. This may have implications when inferring information about the
> geometry of the disk.

<details>
<summary>Parameters</summary>

| Parameter number | Name   | Description |
|------------------|--------|-------------|
| 1  | h      | Height of the corona from the black hole |
| 2  | a      | Spin |
| 3  | inc    | Inclination |
| 4  | rin    | Inner radius of the disk |
| 5  | rout   | Outer radius of the disk |
| 6  | z      | Redshift |
| 7  | Gamma  | Slope |
| 8  | Dkpc   | Distance to source in kpc |
| 9  | Afe    | Iron abundance |
| 10 | logNe  | Disk density |
| 11 | kTe    | Electron temperature of the corona |
| 12 | nH     | Galactic absorption |
| 13 | boost  | Reflection spectrum normalisation |
| 14 | Mass   | Mass of the black hole |
| 15 | honr   | Scale height of the disk |
| 16 | b1     | Emissivity parameter |
| 17 | b2     | Emissivity parameter |
| 18 | fmin   | Minimum frequency of cross spectrum |
| 19 | fmax   | Maximum frequency of cross spectrum |
| 20 | ReIm   | Flag for outputs |
| 21 | phiA   | Phase shift of the reference band |
| 22 | phiAB  | Phase difference between the pivoting and normalisation of the illuminating variability |
| 23 | g      | Ratio of the normalisation between the pivoting and normalisation of the illuminating variability |
| 24 | Anorm  | Normalisation of the model |
| 25 | RESP   | The number of instrument responses used |

</details>

---

<!-- ## Simulators

We also include a number of simulators for the different reltrans model
flavours. These are explicitly for simulating the timing products that reltrans
computes. This results in additional coherence, rms variability and time
exposure parameters. See the environment variables documentation for additional
parameters pertaining to the simulation such as seeding the simulation. There
is no simulator for the reltransPL.

### simrelt

simrelt is the simulator for the reltransDCp model.

**Parameters:**

| Parameter number | Name   | Description |
|------------------|--------|-------------|
| 1  | h      | Height of the corona from the black hole |
| 2  | a      | Spin |
| 3  | inc    | Inclination |
| 4  | rin    | Inner radius of the disk |
| 5  | rout   | Outer radius of the disk |
| 6  | z      | Redshift |
| 7  | Gamma  | Slope |
| 8  | logxi  | Ionisation |
| 9  | Afe    | Iron abundance |
| 10 | logNe  | Disk density |
| 11 | kTe    | Electron temperature of the corona |
| 12 | nH     | Galactic absorption |
| 13 | boost  | Reflection spectrum normalisation |
| 14 | Mass   | Mass of the black hole |
| 15 | fmin   | Minimum frequency of cross spectrum |
| 16 | fmax   | Maximum frequency of cross spectrum |
| 17 | coh2   | Coherence of the simulated signal |
| 18 | phiA   | Phase shift of the reference band |
| 19 | phiAB  | Phase difference between the pivoting and normalisation of the illuminating variability |
| 20 | g      | Ratio of the normalisation between the pivoting and normalisation of the illuminating variability |
| 21 | Anorm  | Assumed flux normalisation of the model |
| 22 | Texp   | Exposure time of observation |
| 23 | pow    | Power averaged over simulated frequency range |
| 24 | RESP   | The number of instrument responses used |

---

### simrtdbl

simrtdbl is the simulator for reltransDbl.

**Parameters:**

| Parameter number | Name    | Description |
|------------------|---------|-------------|
| 1  | h1      | Height of the first corona from the black hole |
| 2  | h2      | Height of the second corona from the black hole |
| 3  | a       | Spin |
| 4  | inc     | Inclination |
| 5  | rin     | Inner radius of the disk |
| 6  | rout    | Outer radius of the disk |
| 7  | z       | Redshift |
| 8  | Gamma   | Slope |
| 9  | logxi   | Ionisation |
| 10 | Afe     | Iron abundance |
| 11 | logNe   | Disk density |
| 12 | kTe     | Electron temperature of the corona |
| 13 | eta_0   | Time-averaged normalization ratio C1/C2 between the two lampposts; sets continuum cutoff and disk ionization |
| 14 | eta     | Fourier frequency dependent normalization ratio C1(νc)/C2(νc) |
| 15 | nH      | Galactic absorption |
| 16 | boost   | Reflection spectrum normalisation |
| 17 | Mass    | Mass of the black hole |
| 18 | fmin    | Minimum frequency of cross spectrum |
| 19 | fmax    | Maximum frequency of cross spectrum |
| 20 | coh2    | Coherence of the simulated signal |
| 21 | phiA    | Phase shift of the reference band of the bottom lamppost |
| 22 | phiAB   | Phase difference between the pivoting and normalisation of the illuminating variability for the bottom lamppost |
| 23 | g       | Ratio of the normalisation between the pivoting and normalisation of the illuminating variability of the bottom lamppost |
| 24 | phiAB2  | Phase difference between the pivoting and normalisation of the illuminating variability for the top lamppost |
| 25 | g2      | Ratio of the normalisation between the pivoting and normalisation of the illuminating variability of the top lamppost |
| 26 | Texp    | Exposure time of observation |
| 27 | pow     | Power averaged over simulated frequency range |
| 28 | RESP    | The number of instrument responses used |

---

### simrtdist

simrtdist is the simulator for rtdist.

**Parameters:**

| Parameter number | Name   | Description |
|------------------|--------|-------------|
| 1  | h      | Height of the corona from the black hole |
| 2  | a      | Spin |
| 3  | inc    | Inclination |
| 4  | rin    | Inner radius of the disk |
| 5  | rout   | Outer radius of the disk |
| 6  | z      | Redshift |
| 7  | Gamma  | Slope |
| 8  | Dkpc   | Distance to source in kpc |
| 9  | logxi  | Ionisation |
| 10 | Afe    | Iron abundance |
| 11 | logNe  | Disk density |
| 12 | kTe    | Electron temperature of the corona |
| 13 | nH     | Galactic absorption |
| 14 | boost  | Reflection spectrum normalisation |
| 15 | Mass   | Mass of the black hole |
| 16 | b1     | Emissivity parameter |
| 17 | b2     | Emissivity parameter |
| 18 | fmin   | Minimum frequency of cross spectrum |
| 19 | fmax   | Maximum frequency of cross spectrum |
| 20 | coh2   | Coherence of the simulated signal |
| 21 | ReIm   | Flag for outputs |
| 22 | phiA   | Phase shift of the reference band |
| 23 | phiAB  | Phase difference between the pivoting and normalisation of the illuminating variability |
| 24 | g      | Ratio of the normalisation between the pivoting and normalisation of the illuminating variability |
| 25 | Anorm  | Assumed flux normalisation of the model |
| 26 | Texp   | Exposure time of observation |
| 27 | pow    | Power averaged over simulated frequency range |
| 28 | RESP   | The number of instrument responses used | -->

---
file_format: mystnb
kernelspec:
  name: python3
---

# Fitting lag-energy spectra with nDspec

This tutorial fits reltrans to a lag-energy spectrum with nDspec. It uses the
same NICER observation of MAXI J1820+070 as
[Fitting time-averaged spectra with nDspec](ndspec_spectra.md), and starts
from the best fit to the time-averaged spectrum found there.

## Example data

In addition to the files used for the time-averaged spectrum, this tutorial
uses the light curves in the `docs/data/lightcurves` folder of the
[nDspec repository](https://github.com/nDspec/nDspec): light curves with
0.03 s time resolution in 42 energy channels, plus a reference band light curve
(`ni1200120106mpu7_sr_reference.lc`), used to calculate the cross spectrum.

```{note}
The data folder is about 250 MB, most of which is the light curves.
```

## Timing properties of the data

Before fitting, it is useful to look at the timing properties of the
observation, as these guide the choice of the Fourier frequency range of the
lag-energy spectrum. The figure below shows the power spectrum of the
0.5–10 keV reference band, and the time lag between a hard (2.07–10 keV) and a
soft (0.50–0.98 keV) band as a function of Fourier frequency, where a positive
lag means that the hard band lags behind the soft band.

The power spectrum shows broad band noise, with a total fractional rms of about
32%, as is typical of the hard state. Below about 1.8 Hz the lags are positive
(hard lags), decreasing from about 1 s at the lowest frequencies to a few ms.
These are the continuum lags that reltrans describes with a pivoting power-law.
Between about 2 and 13 Hz the lags become negative, reaching about −3 to −4 ms
at 5–8 Hz: these soft lags are the signature of reverberation from the disk.
Above about 13 Hz the lags are consistent with zero.

The figure was produced with the code below, which uses
[Stingray](https://docs.stingray.science/en/stable/) (installed as a dependency
of nDspec). The light curves are averaged over segments of 2<sup>10</sup> time
bins (30.72 s), and the soft and hard bands are built by summing the light
curves of the individual energy channels:

```{code-cell} python
:tags: [hide-input, remove-stdout, remove-stderr]
import glob
import re
import numpy as np
import matplotlib.pyplot as plt
from astropy.io import fits
from stingray import Lightcurve, AveragedPowerspectrum, AveragedCrossspectrum

data_dir = "../cache/ndspec/docs/data/" # "/path/to/your/nDspec/docs/data/"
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

## Loading reltrans and the response

As in [Fitting time-averaged spectra with nDspec](ndspec_spectra.md), we set
the reltrans environment variables before the model is first called, load the
library with pyreltrans, and load the NICER response. The cross spectrum also
depends on the reference band, which reltrans reads from the `EMIN_REF` and
`EMAX_REF` environment variables; these must match the reference band used to
compute the data, here 0.5–10 keV:

```{code-cell} python
import os
import pyreltrans
from ndspec.Response import ResponseMatrix

os.environ["MU_ZONES"] = "1"
os.environ["ION_ZONES"] = "20"
os.environ["REV_VERB"] = "0"
os.environ["EMIN_REF"] = "0.5"
os.environ["EMAX_REF"] = "10.0"

rt = pyreltrans.Reltrans()

nicer_matrix = ResponseMatrix(data_dir + "1200120106_rmf.pha")
nicer_matrix.load_arf(data_dir + "1200120106_arf.pha")
```

## Calculating the lag-energy spectrum

We calculate the lag-energy spectrum between 4 and 12 Hz, where the figure
above shows the strongest soft (reverberation) lags. The lags are calculated
from the light curves of each of the 42 energy channels against the
0.5–10 keV reference band, using 5 s segments, following the nDspec tutorial
[Fitting a two dimensional cross spectrum](https://ndspec.readthedocs.io/en/latest/fit_cross_2d.html).
The energy channels are read from the light curve file names, which contain
the range of NICER PI channels (10 eV wide) in each light curve. The highest
light curve extends to the top of the response, so its upper edge is taken
from the response itself, to make sure the two match exactly:

```{code-cell} python
:tags: [hide-input, remove-stdout, remove-stderr]
from ndspec.SimpleFit import load_lc
from stingray.fourier import (avg_cs_from_timeseries, avg_pds_from_timeseries,
                              poisson_level, error_on_averaged_cross_spectrum)

dt = 0.03                       #time resolution of the light curves
segment_size = 5                #seconds
ref_band = [0.5, 10]
freq_band = np.array([4.0, 12.0])

#light curves of the energy channels, sorted by energy, and their edges in keV
channel_files = sorted(glob.glob(lc_dir + "*_sr_*-*.lc"),
                       key=lambda path: int(re.search(r"_sr_(\d+)-", path).group(1)))
pi_ranges = np.array([re.search(r"_sr_(\d+)-(\d+)\.lc", path).groups()
                      for path in channel_files], dtype=int)
channel_edges = np.append(pi_ranges[:, 0]/100, nicer_matrix.emax[-1])

def averaged_power(time, counts, gti):
    results = avg_pds_from_timeseries(time, gti, segment_size, dt, silent=True,
                                      norm="none", fluxes=counts)
    noise = poisson_level(norm="none", n_ph=np.sum(counts)/results.meta["m"])
    return results["freq"], results["power"], noise, results.meta["m"]

time_ref, counts_ref, gti_ref = load_lc(lc_dir + "ni1200120106mpu7_sr_reference.lc")
freq, ref_power, ref_noise, n_segments = averaged_power(time_ref, counts_ref, gti_ref)
in_band = (freq > freq_band[0]) & (freq < freq_band[1])
f_mid = np.mean(freq_band)

lags = np.zeros(len(channel_files))
lags_err = np.zeros(len(channel_files))
for j, path in enumerate(channel_files):
    time_sub, counts_sub, gti_sub = load_lc(path)
    cross = avg_cs_from_timeseries(time_sub, time_ref, gti_sub, segment_size, dt,
                                   silent=True, norm="none",
                                   fluxes1=counts_sub, fluxes2=counts_ref)["power"]
    _, sub_power, sub_noise, _ = averaged_power(time_sub, counts_sub, gti_sub)
    cross_mean = np.mean(cross[in_band])
    _, _, phase_err, _ = error_on_averaged_cross_spectrum(
        cross_mean, np.mean(sub_power[in_band]), np.mean(ref_power[in_band]),
        in_band.sum()*n_segments, sub_noise, ref_noise, common_ref=True)
    lags[j] = np.angle(cross_mean)/(2*np.pi*f_mid)
    lags_err[j] = phase_err/(2*np.pi*f_mid)
```

We then load the lag-energy spectrum into an nDspec `FitCrossSpectrum` object,
together with the response, the reference band, the energy channels, and the
frequency band, time resolution and segment size used to calculate the lags,
and restrict the fit to 0.5–10 keV:

```{code-cell} python
import ndspec.FitCrossSpectrum as fitcross

lags_fit = fitcross.FitCrossSpectrum()
lags_fit.set_coordinates("lags")
lags_fit.set_product_dependence("energy")
lags_fit.set_data(nicer_matrix, ref_band, channel_edges, lags, lags_err,
                  freq_bins=freq_band, time_res=dt, seg_size=segment_size)
lags_fit.ignore_energies(0, 0.5)
lags_fit.ignore_energies(10.0, channel_edges[-1])
```

## Calculating the cross spectrum with reltrans

When fitting timing products, reltrans can either fold the cross spectrum
through the instrument response itself (as it does in Xspec, using `RMF_SET`
and `ARF_SET`), or return the unfolded cross spectrum. In nDspec we recommend
the latter, and letting nDspec fold the model through the response, exactly as
for the time-averaged spectrum. This is selected with a negative `re_im`: for
`re_im = -1` reltrans returns the real part of the unfolded cross spectrum, and
for `re_im = -2` its imaginary part (see
[reltrans model flavours](model_flavours.rst) for the other options). nDspec
then calculates the lags from the folded cross spectrum.

reltrans returns the cross spectrum averaged over the Fourier frequency range
between `flo_hz` and `fhi_hz`, which we fix to the frequency band of the data.
nDspec evaluates cross spectrum models on a grid of Fourier frequencies (set
by the segment size and time resolution), and averages the model over the
frequency band of the data itself; since reltrans has already averaged over
the band, we use the reltrans cross spectrum at every grid frequency inside
the band. Frequencies outside the band are not used by nDspec, so the model
can be left at zero there.

We write a wrapper with the same parameter names as for the time-averaged
spectrum, plus the timing parameters, which returns the complex cross
spectrum as an array of shape (frequencies, energies), as nDspec expects:

```{code-cell} python
from lmfit import Model as LM_Model

def ndspec_reltrans_lags(ear, freqs, h, a, inc, rin, rout, gamma, logxi, afe,
                         lognep, kte, nh, boost, del_a, del_ab, g, norm):
    params = pyreltrans.DCP_Parameters(h=h, a=a, inc=inc, rin=rin, rout=rout,
                                       gamma=gamma, logxi=logxi, afe=afe,
                                       lognep=lognep, kte=kte, nh=nh,
                                       boost=boost, mass=10.0,
                                       flo_hz=freq_band[0], fhi_hz=freq_band[1],
                                       del_a=del_a, del_ab=del_ab, g=g)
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

## Fitting the lag-energy spectrum

The lags constrain the parameters that control the timing properties of the
model. In this example, we keep the geometry and the spectral parameters fixed
to the values found from the time-averaged spectrum, and fit:

* `del_ab` and `g` (`phiAB` and `g` in Xspec), which describe the variability
  of the power-law photon index (Mastroserio et al. 2021);
* `boost`, which sets the strength of the reverberation lags relative to the
  continuum lags.

The lags only depend on the ratio between the model components, and not on
the overall normalisation, so `norm` is kept fixed. The black hole mass sets the
light-crossing time, and therefore the reverberation lag amplitude, so unlike
for the time-averaged spectrum it now matters; here we keep it fixed.

We start from the best fit to the time-averaged spectrum, with all parameters
fixed, then free the timing parameters, fit, and plot the result. Since reltrans
already returns the cross spectrum, we pass the model to nDspec as a `"cross"`
model:

<!-- CHECK: replace with the best-fitting values from the time-averaged fit -->

```{code-cell} python
best_spectral = dict(h=10, a=0.998, inc=30, rin=-1, rout=1e3, gamma=1.6,
                     logxi=3, afe=1, lognep=15, kte=100, nh=0.097, boost=1,
                     norm=1)

lag_params = lag_model.make_params(**best_spectral, del_a=0, del_ab=0, g=0.1)
for par in lag_params.values():
    par.vary = False
lag_params["del_ab"].set(vary=True, min=-np.pi, max=np.pi)
lag_params["g"].set(vary=True, min=0, max=0.5)
lag_params["boost"].set(vary=True, min=0, max=10)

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
energies. reltrans accounts for this offset with the `del_a` parameter (`phiA`
in Xspec), which can be freed if needed. nDspec offers the same correction
with its `renorm_phases` method; the two are degenerate, so they should not be
used together, and for now we recommend using `del_a`.
```

```{note}
The parameter uncertainties returned by `lmfit` are not reliable for models as
complex as reltrans, and should not be used in publications. For parameter
errors, use Bayesian sampling as described in the
[nDspec documentation](https://ndspec.readthedocs.io/en/latest/).
```
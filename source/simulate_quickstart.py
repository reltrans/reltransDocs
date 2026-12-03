"""
Simulates the data used in the nDspec quickstart (ndspec.md):

* quickstart_spectrum.pha: a NICER time-averaged spectrum, as an OGIP file
* quickstart_lags.txt: a NICER lag-energy spectrum between 4 and 12 Hz

Both are simulated from reltransDCp with the same model wrappers as the
quickstart, so the quickstart fits should recover the parameters below. The
files are committed to the repository, so this script only needs to be rerun
if the simulation changes. Run it from anywhere, after `make instrument-files`
and with RELTRANS_TABLES set:

    python source/data/simulate_quickstart.py
"""

import os
import pathlib
import warnings

# reltrans reads these when it is first called
os.environ["MU_ZONES"] = "1"
os.environ["ION_ZONES"] = "20"
os.environ["REV_VERB"] = "0"
os.environ["EMIN_REF"] = "0.5"
os.environ["EMAX_REF"] = "10.0"

import numpy as np
from astropy.io import fits
import pyreltrans
from lmfit import Model as LM_Model
from ndspec.Response import ResponseMatrix
from ndspec.Simulator import simulate_time_averaged
import ndspec.FitCrossSpectrum as fitcross

warnings.filterwarnings("ignore")

OUT_DIR = pathlib.Path(__file__).resolve().parent
DOCS_DIR = OUT_DIR.parents[1]
INST_DIR = DOCS_DIR / "cache" / "reltrans" / "cache" / "instrument-files"

SEED = 42
EXPOSURE = 1e3                      # seconds
FREQ_BAND = np.array([4.0, 12.0])   # Hz, for the lag-energy spectrum
REF_BAND = [0.5, 10.0]              # keV, must match EMIN_REF and EMAX_REF
TIME_RES = 0.03                     # s, sets nDspec's Fourier frequency grid
SEG_SIZE = 5                        # s
MEDIAN_LAG_ERR = 1.5e-4             # s, typical lag error per channel

TRUE_PARAMS = dict(h=6.0, inc=30.0, gamma=1.7, logxi=3.0, del_ab=0.5, g=0.05,
                   norm=1.0)

rt = pyreltrans.Reltrans()


def ndspec_reltrans(ear, h, inc, gamma, logxi, norm):
    params = pyreltrans.DCP_Parameters(h=h, a=0.998, inc=inc, gamma=gamma,
                                       logxi=logxi, mass=10.0)
    return norm*rt.dcp(ear, params)/np.diff(ear)


def ndspec_reltrans_lags(ear, freqs, h, inc, gamma, logxi, del_ab, g, norm):
    params = pyreltrans.DCP_Parameters(h=h, a=0.998, inc=inc, gamma=gamma,
                                       logxi=logxi, mass=10.0,
                                       flo_hz=FREQ_BAND[0], fhi_hz=FREQ_BAND[1],
                                       del_ab=del_ab, g=g)
    params.re_im = -1
    real = rt.dcp(ear, params)
    params.re_im = -2
    imag = rt.dcp(ear, params)

    cross = np.zeros((len(freqs), len(ear) - 1), dtype=complex)
    in_band = (freqs >= FREQ_BAND[0]) & (freqs <= FREQ_BAND[1])
    cross[in_band] = norm*(real + 1j*imag)/np.diff(ear)
    return cross


def main():
    rng = np.random.default_rng(SEED)
    np.random.seed(SEED)    # simulate_time_averaged uses numpy's global state

    nicer = ResponseMatrix(str(INST_DIR / "nicer-rmf6s-teamonly-array50.rmf"))
    nicer.load_arf(str(INST_DIR / "nicer-consim135p-teamonly-array50.arf"))

    # time-averaged spectrum
    spectrum_model = LM_Model(ndspec_reltrans)
    spectrum_params = spectrum_model.make_params(
        **{name: TRUE_PARAMS[name] for name in spectrum_model.param_names})
    counts = simulate_time_averaged(nicer, spectrum_model, spectrum_params,
                                    exposure_time=EXPOSURE)
    spectrum_hdu = fits.BinTableHDU.from_columns(
        [fits.Column(name="CHANNEL", format="J", array=nicer.chans),
         fits.Column(name="COUNTS", format="J", array=counts)],
        name="SPECTRUM")
    spectrum_hdu.header.update(EXPOSURE=EXPOSURE, BACKSCAL=1.0, AREASCAL=1.0,
                               CORRSCAL=0.0, POISSERR=True, TELESCOP="NICER",
                               INSTRUME="XTI", CHANTYPE="PI",
                               DETCHANS=len(nicer.chans), HDUCLASS="OGIP",
                               HDUCLAS1="SPECTRUM", HDUCLAS2="TOTAL",
                               HDUCLAS3="COUNT", HDUVERS="1.2.1")
    for name, value in TRUE_PARAMS.items():
        spectrum_hdu.header[f"HIERARCH TRUE_{name.upper()}"] = value
    spectrum_hdu.header["COMMENT"] = "Simulated with reltransDCp; the TRUE_ " \
                                     "keywords are the simulated parameters"
    fits.HDUList([fits.PrimaryHDU(), spectrum_hdu]).writeto(
        OUT_DIR / "quickstart_spectrum.pha", overwrite=True)

    # lag-energy spectrum, in ~30 channels between 0.5 and 10 keV plus one
    # channel below and above, so the channels cover the whole response.
    # NICER channels are 10 eV wide, so the edges are multiples of 0.01 keV;
    # the top edge is taken from the response so the two match exactly
    inner = np.unique(np.round(np.geomspace(0.5, 10, 31)*100))/100
    channel_edges = np.concatenate([[nicer.emin[0]], inner, [nicer.emax[-1]]])

    lags_fit = fitcross.FitCrossSpectrum()
    lags_fit.set_coordinates("lags")
    lags_fit.set_product_dependence("energy")
    n_chans = len(channel_edges) - 1
    lags_fit.set_data(nicer, REF_BAND, channel_edges,
                      np.zeros(n_chans), np.ones(n_chans),
                      freq_bins=FREQ_BAND, time_res=TIME_RES, seg_size=SEG_SIZE)
    lag_model = LM_Model(ndspec_reltrans_lags, independent_vars=["ear", "freqs"])
    lags_fit.set_model(lag_model, model_type="cross")
    lags_fit.set_params(lag_model.make_params(**TRUE_PARAMS))
    true_lags = lags_fit.eval_model(mask=False)

    # lag errors scale as 1/sqrt(counts) in each channel, normalised so the
    # median error in 0.5-10 keV is MEDIAN_LAG_ERR
    chan_lo = nicer.emin
    chan_counts = np.array([counts[(chan_lo >= lo) & (chan_lo < hi)].sum()
                            for lo, hi in zip(channel_edges[:-1], channel_edges[1:])])
    lags_err = 1/np.sqrt(np.maximum(chan_counts, 1))
    in_ref = (channel_edges[:-1] >= REF_BAND[0]) & (channel_edges[1:] <= REF_BAND[1])
    lags_err *= MEDIAN_LAG_ERR/np.median(lags_err[in_ref])
    lags = true_lags + rng.normal(0, lags_err)

    np.savetxt(OUT_DIR / "quickstart_lags.txt",
               np.column_stack([channel_edges[:-1], channel_edges[1:], lags, lags_err]),
               fmt=["%.2f", "%.2f", "%.6e", "%.6e"],
               header=f"Simulated NICER lag-energy spectrum, {FREQ_BAND[0]:g}-"
                      f"{FREQ_BAND[1]:g} Hz, reference band {REF_BAND[0]:g}-"
                      f"{REF_BAND[1]:g} keV\n"
                      + "".join(f"TRUE_{name.upper()} = {value}\n"
                                for name, value in TRUE_PARAMS.items())
                      + "E_LO(keV) E_HI(keV) LAG(s) LAG_ERR(s)")

    print(f"total counts: {counts.sum()}, lag channels: {n_chans}")


if __name__ == "__main__":
    main()

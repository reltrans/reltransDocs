# XSPEC Quickstart

This tutorial assumes that you have already installed reltrans, and that the source files are in the location `/path/to/your/reltrans/` (see [here](https://reltrans.github.io/reltransDocs/installation.html) for how to install reltrans). We will run through the basics of getting reltrans models up and running within XSPEC, assuming that the reader is a seasoned XSPEC user (but a novice reltrans user).

## Download example response files

Later on in this tutorial, we will need to have some insreument response files to hand. We will therefore download some example NICER response files from the reltrans repository with the following commands:
```
cd /path/to/your/reltrans/
make instrument-files
```
The files will now be in a directory called `/path/to/your/reltrans/cached/instrument-files/`.

## Generate a time-averaged spectrum

We will first load reltrans into XSPEC with the default setup. From any directory, open XSPEC and load reltrans:
```
xspec
lmod xsreltrans /home/path-to-my-reltrans/reltrans/build/xspec
```

We will now load the reltransDCp model flavour:
```
model reltransDCp
```
When you enter the default model parameters (i.e. either by entering `/*` or pressing return for every parameter), the following is printed to screen:
```
 ----------------------------------------------------
  *** ENVIRONMENT VARIABLES *** 

 RADIAL ZONES          20
 ANGLE ZONES           1
 A_DENSITY:           0 Density profile is constant
 VERBOSE is            0
 REFVAR is            1
 IONVAR is            1
 ----------------------------------------------------
 ```
This lists the environment variables that the model is using. In this case, we are using the default values. Later in this tutorial, we will change some of the environment variables to other values. The parameters in this case are:

 ```
========================================================================
Model reltransDCp<1> Source No.: 1   Active/Off
Model Model Component  Parameter  Unit     Value
 par  comp
   1    1   reltransDCph          Rg/Rh    6.00000      +/-  0.0          
   2    1   reltransDCpa                   0.998000     frozen
   3    1   reltransDCpinc        deg      30.0000      +/-  0.0          
   4    1   reltransDCprin        Rg/ISCO  -1.00000     +/-  0.0          
   5    1   reltransDCprout       Rg       1000.00      frozen
   6    1   reltransDCpz                   0.0          frozen
   7    1   reltransDCpGamma               2.00000      +/-  0.0          
   8    1   reltransDCplogxi               3.00000      +/-  0.0          
   9    1   reltransDCpAfe                 1.00000      +/-  0.0          
  10    1   reltransDCplogNe               15.0000      +/-  0.0          
  11    1   reltransDCpkTe        keV      60.0000      +/-  0.0          
  12    1   reltransDCpnH         10^22    0.0          +/-  0.0          
  13    1   reltransDCpboost               1.00000      frozen
  14    1   reltransDCpMass       Msun     4.60000E+07  frozen
  15    1   reltransDCpfmin       Hz       0.0          frozen
  16    1   reltransDCpfmax       Hz       0.0          frozen
  17    1   reltransDCpReIm                -1.00000     frozen
  18    1   reltransDCpphiA       rad      0.0          frozen
  19    1   reltransDCpphiAB      rad      0.0          frozen
  20    1   reltransDCpg                   0.0          +/-  0.0          
  21    1   reltransDCpRESP                1.00000      frozen
  22    1   reltransDCpnorm                1.00000      +/-  0.0          
________________________________________________________________________
```
Because we have set `p15=fmin=0`, `p16=fmax=0` and `p17=ReIm=-1`, the output of the model is a time-averaged spectrum. To plot the model, we will setup a dummy energy grid, create an xwindow and type a plot command:
```
dummy 0.1 100.0 8000
cpd /xw
iplot eemodel
```
This will create the following plot in an xwindow:

![](./figures/first_reltransDCp_output.png)

## Generate a lag vs energy spectrum

Returning to the xspec prompt (by typing `q`), we will now plot a lag vs energy spectrum in the frequency range $1-2\times 10^{-5}$ Hz, assuming a reference band of 1-10 keV. To do this, we will first change the `ReIm` parameter to a time lag setting:
```
newpar 17 -4
```
We then must change the frequency range settings:
```
newpar 15 1e-5
newpar 16 2e-5
```
We will be prompted to enter minimum and maximum reference band energies. For a 1-10 keV reference band, we enter:
```
1.0
10.0
```
We can look at the lag vs energy spectrum with:
```
iplot model
log off
log x
r
```
Note that the command was `model`, not `eemodel`. The y-axis will be labelled as ${\rm Photons}~{\rm cm}^{-2}~{\rm s}^{-1}~{\rm keV}^{-1}$, but this is not really what is being plotted (it is just what XSPEC thinks is being plotted). To correct the y-axis label, you can use the command:
```
la y Time Lag (s)
p
```
This will produce the following plot:
![](./figures/First_Lag.png)

## Account for telescope response

The lag spectrum calculated above completely ignores the telescope response matrix. It is therefore not suitable for fitting to data. To produce something that can be compared to data, we need to change the `ReIm` parameter.





```
newpar 17 6
```
You will then be promted to enter response files. Because we compiled reltrans with the option `instrument-files` at the start of this tutorial, we have a NICER response file to give to the model. So when prompted for an rmf (or rsp) file, enter:
```
/path/to/your/reltrans/cache/instrument-files/nicer-rmf6s-teamonly-array50.rmf
```
When then prompted for an arf file, enter:
```
/path/to/your/reltrans/cache/instrument-files/nicer-consim135p-teamonly-array50.arf
```
You will then be prompted to re-enter the minimum and maximum energies of the reference band. Entering `1.0` and `10` again, the lag vs energy spectrum (again obtaind with `iplot model`) now looks like this:
![](./figures/NICER_Lag.png)
We see that the soft X-ray line features have been washed out, and the lag is not defined above $\approx 12$ keV because NICER has no effective area at these energies. For an in-depth discussion about instrument respone effects, see Section 4.1 of [Ingram et al (2019)](https://scixplorer.org/abs/2019MNRAS.488..324I/abstract).

Note that switching `ReIm` from negative to positive tells reltrans to account for the telescope response in the reference band, and changing `|ReIm|` from 4 to 6 tells reltrans to account for the response in the subject bands. It is `ReIm=6` that should be used when fitting the lag vs energy spectrum to observational data.

## Change environment variables

We will now change environment variables. To do so, we must exit xspec:
```
quit
y
```
We can now change some environment variables from their default values. Let us first use the Shakura-Sunyaev Zone A radial density profile instead of assuming a constant density. In bash variants, the command is:
```
export A_DENSITY=1
```
We can also set the response files and reference band energies as environment variables so that we won't be prompted for them in XSPEC:
```
export RMF_SET=/path/to/your/reltrans/cache/instrument-files/nicer-rmf6s-teamonly-array50.rmf
export ARF_SET=/path/to/your/reltrans/cache/instrument-files/nicer-consim135p-teamonly-array50.arf
export EMIN_REF=1.0
export EMAX_REF=10.0
```
Now we can open XSPEC and load the model:
```
xspec
lmod xsreltrans /home/path-to-my-reltrans/reltrans/build/xspec
model reltransDCp
```
When we enter fmin=1e-5, fmax=2e-5, ReIm=6 and default parameters otherwise, we get the following lag vs energy plot (without being prompted for response files or reference band energies):
![](./figures/Lag_Adens1.png)
This is subtly different from the plot above because we are using a different radial density profile than before.

## Continuum lags

We will now vary the continuum lag parameters to briefly show their effect (for an in-depth discussion, see Section 3.1 of [Mastroserio et al (2021)](https://scixplorer.org/abs/2021MNRAS.507...55M/abstract)). We will change `p19=phiAB` and `p20=g`:
```
newpar 19 -1.0
newpar 20 0.2
```
which changes the lags to:
![](./figures/with_cont.png)

## Real and imaginary parts of the cross spectrum

We will now plot the imaginary part of the cross spectrum instead of the time lag. We do this with the following commands:
```
newpar 17 2
iplot eemo
log off
log x
r
```
The plot then looks like this:
![](./figures/ImG.png)
Note that this is in the exact same units as a spectrum, so we can plot it as `eemo` and leave the default XSPEC y-axis label.

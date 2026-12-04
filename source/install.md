# Installation and setup

```{note}
If you encounter issues installing Reltrans, please consult the [Help][help]
page or open an Issue on our [Github Repository][reltrans-repo].
```

The following documentation details various ways to install the Reltrans model
and library.

## Prerequisites

- A Fortran compiler
- A Python (>=3.10) environment
- If using XSPEC, you will also require a local [HEASoft installation][heasoft-install].


## Installation

All Reltrans installations start with the same recipe:
```bash
# Clone the source code:
git clone https://github.com/reltrans/reltrans
cd reltrans

# Install dependencies:
pip install xspectrampoline kerrz-lib

# Compile the library:
make

# Fetch the normalised reflection tables:
make fetch-tables

# And follow instructions printed to the terminal.
```

```{warning}
Make sure you set the `RELTRANS_TABLES` [environment variable][reltrans-env-var] path, as instructed in the prinout after fetching the tables.
```

- To use Reltrans with **Python**, also run:

  ```bash
  make python
  pip install .
  ```

- To use Reltrans with **XSPEC**, first set your `HEADAS` environment variable, then run:

  ```bash
  make xspec
  ```

  and follow the instructions printed to the terminal.


All compiled libraries and wrappers can be found in `./build`. Use `make clean` to reset and cleanup the Reltrans build at any point.

To compile with a different Fortran compiler, use:
```bash
make FC=/path/to/fortran/compiler
```

## Getting started

- To use the Reltrans **library**, see e.g. the {doc}`Fortran Quickstart <quickstart-fortran>`

- For using the **Python** wrapper, see the {doc}`Python Quickstart <pyreltrans>`

- For **fitting Reltrans**, see the {doc}`nDspec Quickstart <quickstart-ndspec>` (Recommended!)

- For **simulating** with Reltrans, see the {doc}`Simulation Quickstart <pyreltrans_simulations>`

- For using the **XSPEC** model, see the {doc}`XSPEC Quickstart <xspec_quickstart>`

## Details on the reflection tables

The normalised reflection spectra tables can be downloaded from our model data
release using the Makefile target, as indicated above in the installation
instructions:
```bash
make fetch-tables
```
This will put the tables in `./cache/tables`. The [`RELTRANS_TABLES`
environment variables][reltrans-env-var] must be then set to point to this
location:
```bash
export RELTRANS_TABLES="$(realpath ./cache/tables)"
```
We recommend putting this at the end of your `.bashrc` file so that subsequent
shells you start pick it up:
```bash
echo "export RELTRANS_TABLES=\"$(realpath ./cache/tables)\"" >> ~/.bashrc
```

Reltrans uses [XILLVER reflection tables][xillver], in particular
`xillverCp_v3.4.fits`, to parametrise the reflection spectra. The table, as
downloaded from the XILLVER homepage, is not yet correctly normalised for use
in Reltrans. The Reltrans source code includes a [Python script for
re-normalising][python-norm-script] the tables according to Appendix A. 1 of
[Dauser et al. 2016][dauser-2016],

$$
\int_{0.1~\text{keV}}^{1~\text{MeV}}
    F_\text{X}(E) \text{d} E
    = 10^{-20} \frac{n_e \xi}{4 \pi}.
$$

In order to undo the parameter dependent normalisation here, each table is
divided by a factor $10^{\log \xi + \log n_e - 15}$ in the normalisation script.

To normalise the tables yourself, run the `renormalise_table.py` script in the
same directory as your XILLVER tables.

## For developers

To compile Reltrans for debugging, use `DEBUG=1` for any target, e.g.
```
make DEBUG=1
```
This will compile the Reltrans library with debug symbols, disable compiler
optimisations, and avoids the one-time FFTW tuning step when first invoking the
model. It is useful when you want to quickly compile and test the model, but
incurs a significant performance penalty and should not be used for fitting.

To run the test suite, first `pip install pytest` and then run
```
python3 -m pytest -vvv test
```
The test suite contains a number of end-to-end regression tests as well as some
particular unit tests for core functions in the Reltrans library.

To compile with test coverage enabled, use
```
make COVERAGE=1
```
This will then write the coverage files to the current directory when using the
Reltrans library. We keep track of the test coverage using [Codecov][reltrans-codecov] .

Reltrans also has a target for compiling with a memory sanitizer to quickly
scan for memory issues. To compile with `libasan`, use
```
make SANITIZE=1 DEBUG=1
make SANITIZE=1 DEBUG=1 exe
```
and run the debugging executable in `./build/bin/relcli`.


The Reltrans documentation is kept in a [seperate repository][reltrans-docs] in
our GitHub organisation.


[dauser-2016]: https://scixplorer.org/abs/2016A%26A...590A..76D/abstract
[xillver]: https://sites.srl.caltech.edu/~javier/xillver/
[heasoft-install]: https://heasarc.gsfc.nasa.gov/docs/software/lheasoft/download.html
[reltrans-repo]: https://github.com/reltrans/reltrans
[reltrans-docs]: https://github.com/reltrans/reltransDocs
[reltrans-codecov]: https://app.codecov.io/gh/reltrans/reltrans
[quickstart-xspec]: ""
[quickstart-fortran]: ""
[quickstart-python]: ""
[quickstart-ndspec]: ""
[quickstart-simulation]: ""
[reltrans-env-var]: ""
[help]: help
[python-norm-script]: https://github.com/reltrans/reltrans/blob/main/renormalise_table.py

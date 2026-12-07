# Environment Variables

There are a number of environment variables that can be used to configure
Reltrans. These must be set ideally before loading Reltrans. This is especially
important if you want to use Reltrans in XSPEC, as the model cannot be reset.

The environment variables configure the one-time-setup that Reltrans performs
when first invoked, such as configuring which instrument files to use, which
energy range to use for the reference band, or how many ionisation or angular
zones to use.

Detailed descriptions of some of the parameters can be found further down on
this page.

| Name              | Short Description                            | Type    | Default | Notes             |
| ----------------- | -------------------------------------------- | ------- | ------- | ----------------- |
| `A_DENSITY`       | Disc density profile mode to use.            | Integer | 0       | -                 |
| `ARF_SET`         | Path to the instrument ARF.                  | String  | -       | -                 |
| `BACKSCL`         | Background rescaling.                        | Float   | -       | Simulations only. |
| `EMAX_REF`        | The upper edge of the reference band energy. | Float   | -       | -                 |
| `EMIN_REF`        | The lower edge of the reference band energy. | Float   | -       | -                 |
| `ION_ZONES`       | The number of ionisation zones.              | Integer | 20      | -                 |
| `MU_ZONES`        | The number of angular zones.                 | Integer | 1       | -                 |
| `RELTRANS_TABLES` | Path of file system to the model tables.     | String  | -       | -                 |
| `REV_VERB`        | Verbosity of the model                       | Integer | 0       | Simulations only. |
| `RMF_SET`         | Path to the instrument RMF.                  | String  | -       | -                 |
| `SEED_SIML`       | The RNG seed.                                | Integer | -       | Simulations only. |


## `A_DENSITY`

Reltrans implements two models for the accretion disc density profile. It is
only used when calculating the ionisation zones, and so has no effect if
`ION_ZONES = 1`.

- `A_DENSITY = 0`: constant density (i.e. unchanging with radius).
- `A_DENSITY = 1`: Shakura--Sunyaev A density profile.


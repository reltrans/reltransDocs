import pathlib
import dataclasses
import pyreltrans
import tabulate

THIS_DIR = pathlib.Path(__file__).absolute().parent

@dataclasses.dataclass
class Parameter:
    min_val: float
    max_val: float
    real_name: str = ""
    kwargs: dict = dataclasses.field(default_factory=dict)
    short_description: str = ""
    description: str = ""
    units: str = ""
    auto_generate: bool = True
    fittable: bool = True
    # If the suffix path is set, this points to a document that should be
    # included as part of the `parameters.md` file under this parameter after
    # the auto-generated documentation has been included.
    #
    # The path should be relative to this file.
    suffix_path: pathlib.Path | None = None


PARAMETERS_INFO = {
    "gamma": Parameter(
        1.0,
        3.0,
        short_description="The power-law index of the continuum (coronal) spectrum.",
        real_name="Gamma",
    ),
    "inc": Parameter(
        2.0,
        88.0,
        short_description="The inclination of the observer.",
        real_name="Observer inclination",
        units="$^\\circ$",
    ),
    "logxi": Parameter(
        0.0,
        4.7,
        short_description="The (logarithm base 10 of the) ionisation parameter.",
        real_name="Peak ionisation",
    ),
    "h": Parameter(
        5.0,
        20.0,
        short_description="The height of the lamppost.",
        units="$r_\\text{g}$",
        real_name="Coronal height",
    ),
    # TODO: negative values
    "rin": Parameter(
        -1.0,
        -10.0,
        short_description="The inner radius of the accretion disc.",
        units="$r_\\text{g}$",
        real_name="Inner disc radius",
    ),
    "rout": Parameter(
        100.0,
        1000.0,
        short_description="The outer radius of the accretion disc.",
        units="$r_\\text{g}$",
        real_name="Outer disc radius",
        kwargs={"spacing": "log"},
    ),
    "a": Parameter(
        -0.998,
        0.998,
        short_description="The black hole (dimensionless) spin.",
        real_name="Spin",
    ),
    "zcos": Parameter(
        0.0,
        2.0,
        short_description="The cosmological redshift factor in $(1 + z)$.",
        real_name="Cosmological redshift",
    ),
    "afe": Parameter(
        1.0,
        5.0,
        units="solar units",
        short_description="The iron abundance of the accretion disc in solar units.",
        real_name="Iron abundance",
    ),
    "lognep": Parameter(
        15.0,
        17.0,
        short_description="The electron number density of the disc plasma. If the `A_DENSITY` environment variable is `0` then the disc is assumed to be constant density for all radii.",
        real_name="Disc density",
    ),
    "kte": Parameter(
        40.0,
        400.0,
        short_description="The (observed) electron temperature of the corona.",
        real_name="Electron temperature",
        units="keV",
    ),
    "nh": Parameter(
        0.0,
        0.1,
        short_description="The hydrogen column density of line-of-sight absorption. This parameter is used only for invoking `tbabs` to calculate the absorption.",
        real_name="Hydrogen absorption column density",
        kwargs={"ax1_y_lims": (2e1, 7e1)},
    ),
    "boost": Parameter(
        1.0,
        5.0,
        short_description="The boost parameter controls is a multiplicative factor used on the reflection component of the spectrum. A negative value will only return the reflection component without the continuum.",
        real_name="Reflection boost parameter",
    ),
    "mass": Parameter(
        1e1,
        1e3,
        units="$M_\\odot$",
        short_description="The black hole mass in solar units.",
        real_name="Mass",
        kwargs={"spacing": "log"},
    ),
    "re_im": Parameter(
        -1,
        8,
        short_description="Model output switch",
        real_name="ReIm",
        auto_generate=False,
        suffix_path=pathlib.Path("parameter_suffix_reim.md"),
        fittable=False,
    ),
    "fhi_hz": Parameter(
        0,
        0,
        short_description="The high Fourier frequency edge.",
        real_name="High frequency",
        units="Hz",
        auto_generate=False,
        suffix_path=pathlib.Path("parameter_suffix_fhi_hz.md"),
        fittable=False,
    ),
    "flo_hz": Parameter(
        0,
        0,
        short_description="The lower Fourier frequency edge.",
        units="Hz",
        description="See [`fhi_hz` (High Frequency)](#fhi-hz-high-frequency).",
        real_name="Low frequency",
        auto_generate=False,
        fittable=False,
    )
}

# This is a debug assertion that checks that all of the parameters we are
# documenting are actually model paramters of at least one of the Reltrans
# model flavours.
_all_parameters = set(f.name for f in dataclasses.fields(pyreltrans.DCP_Parameters))
for key in PARAMETERS_INFO.keys():
    assert key in _all_parameters, f"Unknown parameter: {key}"

PARAMETERS_ORDER = list(sorted(PARAMETERS_INFO.keys()))

PARAMETERS_HEADER = """---
file_format: mystnb
kernelspec:
  name: python3
---

```{code-cell} python
:tags: [remove-cell]
import common_context
```

# Parameters

The table below provides a brief summary of the parameters, their names, and
the units used across all the different reltrans model flavours. For the
specific parameters used by a model, see [Models](models.html). Click on the
_Jump to section_ hyperlink to jump to the section of this page that describes
the parameter in more detail.
"""

PARAMETERS_FOOTER = ""


def _parameter_plot(
    param_name: str, min_val: float, max_val: float, kwargs: dict
) -> str:
    keywords = ",".join(
        f"{key}={value if type(value) != str else f'"{value}"'}"
        for (key, value) in kwargs.items()
    )
    if keywords:
        keywords = ", " + keywords

    return f"""```{{code-cell}} python
:tags: [remove-input]
from pyreltrans import DCP_Parameters
common_context.parameter_plot(DCP_Parameters, "{param_name}", {min_val}, {max_val} {keywords})
```
"""


def _parameter_docs(param_name: str) -> str:
    info = PARAMETERS_INFO[param_name]

    body = []

    body.append(info.short_description)

    if not info.fittable:
        body.append("This is **not a fittable** parameter.")

    body.append("")

    if info.auto_generate:
        body.append(_parameter_plot(param_name, info.min_val, info.max_val, info.kwargs))

    if info.suffix_path:
        body.append((THIS_DIR / info.suffix_path).read_text())

    if info.description:
        body.append(info.description)

    body_text = "\n".join(body)

    real_name = ""
    if info.real_name:
        real_name = f" {info.real_name}"

    return f"""## `{param_name}`{real_name}
{body_text}
"""


def _link_name(param, real_name) -> str:
    return "#" + (param + " " + real_name).lower().replace(" ", "-").replace("_", "-")


def _parameter_table() -> str:
    rows = []
    for param in PARAMETERS_ORDER:
        info = PARAMETERS_INFO[param]
        row = [
            f"`{param}`",
            info.real_name,
            info.units,
            "Yes" if info.fittable else "-",
            f"[_Jump to section_]({_link_name(param, info.real_name)})",
        ]
        rows.append(row)
    return tabulate.tabulate(
        rows,
        headers=["Parameter", "Name", "Units", "Fittable", "Section"],
        tablefmt="github",
    )


def generate_document(app) -> str:
    output = PARAMETERS_HEADER

    output += _parameter_table()

    output += "\n\n"

    for param in PARAMETERS_ORDER:
        output += _parameter_docs(param)

    output += PARAMETERS_FOOTER
    return output

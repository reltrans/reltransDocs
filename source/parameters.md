---
file_format: mystnb
kernelspec:
  name: python3
---

```{code-cell} python
:tags: [remove-cell]
import common_context
```

# Parameters

## Gamma

Example parameter plot:

```{code-cell} python
:tags: [remove-input]
from pyreltrans import DCP_Parameters
common_context.parameter_plot(DCP_Parameters, "gamma", 1.0, 3.0)
```

## Height

Example parameter plot:

```{code-cell} python
:tags: [remove-input]
from pyreltrans import DCP_Parameters
common_context.parameter_plot(DCP_Parameters, "h", 5.0, 50.0, spacing="log")
```

## Observer inclination

Example parameter plot:

```{code-cell} python
:tags: [remove-input]
from pyreltrans import DCP_Parameters
common_context.parameter_plot(DCP_Parameters, "inc", 2.0, 88.0)
```

## Ionisation

Example parameter plot:

```{code-cell} python
:tags: [remove-input]
from pyreltrans import DCP_Parameters
common_context.parameter_plot(DCP_Parameters, "logxi", 0.0, 3.0)
```

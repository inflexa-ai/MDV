# inflexa-mdvtools

`inflexa-mdvtools` is a fork of `mdvtools` 1.3.0, the Python package of the Multi-Dimensional Viewer (MDV).
The fork changes the dependency pins of `mdvtools` to version ranges.
These ranges include the package versions of the Inflexa package store, for example anndata 0.13, spatialdata 0.8, and numpy 2.5.
The fork also has the code changes that make the conversions work on these versions.
The import name stays `mdvtools`.

- Fork source: https://github.com/inflexa-ai/MDV (branch `inflexa`)
- Upstream: https://github.com/Taylor-CCB-Group/MDV (tag `v1.3.0`)

Do not install `inflexa-mdvtools` and `mdvtools` in the same environment, because each package gives the `mdvtools` module.

## About MDV Tools

**Multi-Dimensional Viewer (MDV)** is a web-based application for analysing and visualising
large, multi-dimensional data (single-cell, spatial, and general tabular data). `mdvtools`
is the Python package for **creating, manipulating, and viewing MDV projects** — including a
lightweight local server and the ability to export a project as a static website.

## Installation

```bash
pip install inflexa-mdvtools
```

This installs the **slim core**: everything you need to build, manipulate, view, and serve
MDV projects, including spatial-data support.

For the **full application** — database-backed project management, the chat/LLM assistant,
and authentication — install the `app` extra:

```bash
pip install "inflexa-mdvtools[app]"
```

If you call a full-app feature on a slim install, you'll get a clear message telling you to
`pip install "inflexa-mdvtools[app]"` rather than a cryptic import error.

## Quickstart

Create and serve an MDV project from the `pbmc3k` example dataset. `folder` is where the
project is stored — any location you can write to; it's created if it doesn't exist.

```python
import scanpy
from mdvtools.conversions import convert_scanpy_to_mdv
from mdvtools.serverlite import serve_project

folder = "/path/to/mytestproject"
data = scanpy.datasets.pbmc3k_processed()

project = convert_scanpy_to_mdv(folder, data)
serve_project(project)            # serves at http://localhost:5050
```

Open http://localhost:5050 in your browser to explore the project. The project files live in
`folder` and can be re-served later or exported as a static site.

There's also a command-line interface:

```bash
mdvtools --help
```

## License

GPL-3.0-only. See the [fork repository](https://github.com/inflexa-ai/MDV) and the [upstream repository](https://github.com/Taylor-CCB-Group/MDV).

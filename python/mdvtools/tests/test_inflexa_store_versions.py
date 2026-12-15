"""The conversions on the package versions of the Inflexa package store.

The store resolves each arch on its own, thus ``store-constraints.<arch>.txt``
holds the pins of one arch. Run this file in an environment that was installed
with ``-c`` and that file, and name the same file in INFLEXA_STORE_CONSTRAINTS.
"""

import json
import os
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from mdvtools.conversions import convert_scanpy_to_mdv
from .mock_anndata import create_minimal_anndata

STORE_ROOTS = ("anndata", "pandas", "scanpy", "numpy", "spatialdata", "spatialdata-io", "zarr")


def _store_pins() -> dict[str, str]:
    constraints_file = os.environ.get("INFLEXA_STORE_CONSTRAINTS")
    if not constraints_file:
        pytest.skip("INFLEXA_STORE_CONSTRAINTS names no store constraints file")
    constraints = Path(__file__).resolve().parents[2] / constraints_file
    pins = {}
    for line in constraints.read_text().splitlines():
        if "==" in line:
            name, pinned = line.strip().split("==", 1)
            pins[name.lower()] = pinned
    return pins


def test_environment_matches_store_pins():
    pins = _store_pins()
    assert {name: version(name) for name in STORE_ROOTS} == {name: pins[name] for name in STORE_ROOTS}
    mismatched = {}
    for name, pinned in pins.items():
        try:
            installed = version(name)
        except PackageNotFoundError:
            continue
        if installed != pinned:
            mismatched[name] = (installed, pinned)
    assert mismatched == {}


def _read_json(path: Path):
    return json.loads(path.read_text())


def test_scanpy_project_on_store_versions(tmp_path):
    adata = create_minimal_anndata(n_cells=40, n_genes=12)
    adata.obsm["X_umap"] = np.random.default_rng(0).normal(size=(adata.n_obs, 2))

    mdv = convert_scanpy_to_mdv(str(tmp_path / "project"), adata, delete_existing=True)

    datasources = {ds["name"]: ds for ds in _read_json(Path(mdv.dir) / "datasources.json")}
    assert set(datasources) >= {"cells", "genes"}
    columns = {c["field"]: c for c in datasources["cells"]["columns"]}
    assert columns["cell_type"]["datatype"] == "text"
    assert {"X_umap_1", "X_umap_2"} <= set(columns)
    assert (Path(mdv.dir) / "datafile.h5").is_file()


def _write_spatialdata(path: Path) -> None:
    import dummy_spatialdata as ds
    from dummy_spatialdata import generate_anndata

    n_cells, size = 200, 128
    rng = np.random.default_rng(0)
    adata = generate_anndata(n_obs=n_cells, n_vars=10)
    adata.X = np.asarray(adata.X, dtype=np.float32)
    adata.obsm["spatial"] = rng.uniform(0, size, (n_cells, 2)).astype(np.float32)
    adata.obs["cell_type"] = pd.Categorical.from_codes(
        np.arange(n_cells) % 3, categories=["a", "b", "c"]
    )
    shape = {"x": size, "y": size}
    sdata = ds.generate_dataset(
        images=[{"type": "rgb", "shape": shape, "coordinate_system": ["global"]}],
        shapes=[{"n": n_cells, "type": "circle", "shape": shape, "coordinate_system": ["global"]}],
        tables=[{"table": adata, "element": "shape", "element_index": 0}],
        coordinate_systems={"global": {"transformations": ["identity"], "shape": shape}},
        SEED=0,
    )
    sdata.write(str(path))


def test_spatial_project_on_store_versions(tmp_path):
    from mdvtools.spatial.conversion import (
        SpatialDataConversionArgs,
        convert_spatialdata_to_mdv,
    )

    store = tmp_path / "sample.zarr"
    _write_spatialdata(store)
    temp = tmp_path / "temp"
    temp.mkdir()

    mdv = convert_spatialdata_to_mdv(
        SpatialDataConversionArgs(
            spatialdata_path=str(store),
            output_folder=str(tmp_path / "project"),
            temp_folder=str(temp),
        )
    )

    project = Path(mdv.dir)
    assert (project / "spatial" / "sample.zarr" / "images").is_dir()
    regions = mdv.get_datasource_metadata("cells")["regions"]["all_regions"]
    assert any("viv_image" in region for region in regions.values())
    assert "VivMdvRegionReact" in (project / "views.json").read_text()


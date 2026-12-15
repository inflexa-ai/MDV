import json
import subprocess
import sys


def test_text_column_is_text(tmp_path):
    csv = tmp_path / "cells.csv"
    csv.write_text("name,score\na,1.5\nb,2.5\nc,3.5\n")
    out = tmp_path / "out"

    subprocess.run(
        [sys.executable, "-m", "mdvtools.csv_to_static", "-i", str(csv), "-o", str(out)],
        check=True,
    )

    (datasource,) = json.loads((out / "datasources.json").read_text())
    columns = {c["field"]: c["datatype"] for c in datasource["columns"]}
    assert columns == {"name": "text", "score": "double"}


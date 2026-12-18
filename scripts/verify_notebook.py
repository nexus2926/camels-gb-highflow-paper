"""Check clean notebook syntax and verify the archived executed notebook."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def verify():
    manifest = json.loads((ROOT / "provenance/implementation.json").read_text(encoding="utf-8"))
    path = ROOT / manifest["notebook"]
    notebook = json.loads(path.read_text(encoding="utf-8"))
    hashes = []
    code = []
    for index, cell in enumerate(notebook["cells"], start=1):
        if cell["cell_type"] != "code":
            continue
        if cell.get("outputs") or cell.get("execution_count") is not None:
            raise ValueError(f"Code cell {index} contains execution output.")
        source = "".join(cell["source"])
        compile(source, f"{path.name}: cell {index}", "exec")
        code.append(source)
        hashes.append(hashlib.sha256(source.encode("utf-8")).hexdigest())
    if hashes != manifest["code_cell_sha256"]:
        raise ValueError("The code cells differ from the recorded implementation.")
    config = json.loads((ROOT / "provenance/publication_config.json").read_text(encoding="utf-8"))
    implementation = manifest["published_analysis_implementation_id"]
    if implementation != config["implementation_sha256"] or not any(
        f'IMPLEMENTATION_SHA256 = "{implementation}"' in cell for cell in code
    ):
        raise ValueError("Notebook and publication configuration identifiers differ.")
    executed_path = ROOT / manifest["executed_notebook"]
    executed_bytes = executed_path.read_bytes()
    checksum = manifest["reference_artifact_sha256"][executed_path.name]
    if hashlib.sha256(executed_bytes).hexdigest() != checksum:
        raise ValueError("The executed notebook differs from the original publication run.")
    executed = json.loads(executed_bytes)
    executed_cells = [cell for cell in executed["cells"] if cell["cell_type"] == "code"]
    if ["".join(cell["source"]) for cell in executed_cells] != code:
        raise ValueError("The clean and executed notebook code cells differ.")
    if any(cell.get("execution_count") is None for cell in executed_cells) or not any(
        cell.get("outputs") for cell in executed_cells
    ):
        raise ValueError("The executed notebook is missing its execution record.")
    print(f"Verified {len(hashes)} matching code cells and the original executed notebook checksum.")


if __name__ == "__main__":
    verify()

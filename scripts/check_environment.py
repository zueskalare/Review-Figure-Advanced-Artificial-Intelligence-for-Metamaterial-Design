#!/usr/bin/env python3
"""Check dependencies and the real-valued PETSc/MUMPS backend."""
import contextlib
import importlib
import importlib.metadata as metadata
import io
import json
import hashlib
from pathlib import Path
import platform
import sys


def main():
    versions = {"python": platform.python_version(), "system": platform.system(), "machine": platform.machine()}
    for name in ("numpy", "scipy", "matplotlib", "PIL", "jax", "jaxlib", "pyvista", "meshio", "gmsh", "svgelements"):
        module = importlib.import_module(name)
        versions[name] = getattr(module, "__version__", "installed")
    with contextlib.redirect_stdout(io.StringIO()):
        from jax_fem.solver import solver
        from jax_fem.generate_mesh import rectangle_mesh
    from petsc4py import PETSc
    import numpy as np
    versions["jax-fem"] = metadata.version("jax-fem")
    versions["petsc"] = PETSc.Sys.getVersion()
    versions["mumps"] = PETSc.Sys.hasExternalPackage("mumps")
    if not versions["mumps"]:
        raise SystemExit("Figures 2 and 10 require PETSc with MUMPS.")
    if np.issubdtype(PETSc.ScalarType, np.complexfloating):
        raise SystemExit("Install a real-valued PETSc build.")
    source_dir = Path(importlib.util.find_spec("jax_fem").origin).parent
    expected = json.loads((Path(__file__).resolve().parents[1] / "environment/tested_versions.json").read_text())
    mismatches = [name for name, digest in expected["jax_fem_source_sha256"].items()
                  if not (source_dir / name).exists() or hashlib.sha256((source_dir / name).read_bytes()).hexdigest() != digest]
    if mismatches:
        raise SystemExit("JAX-FEM source differs from the pinned revision: " + ", ".join(mismatches))
    versions["jax_fem_revision"] = expected["jax_fem_revision"]
    print(json.dumps(versions, indent=2))


if __name__ == "__main__":
    main()

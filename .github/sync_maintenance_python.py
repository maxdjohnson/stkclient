"""Derive maintenance Python settings from the asdf pin without changing runtime support."""

import re
from pathlib import Path

pin = re.search(r"^python (3\.\d+)\.\d+$", Path(".tool-versions").read_text(), re.MULTILINE)
if not pin:
    raise SystemExit("Expected a stable Python 3.x.y pin in .tool-versions")
series = pin[1]

docs = Path(".readthedocs.yml")
build, count = re.subn(r'(?m)^    python: "3\.\d+"$', f'    python: "{series}"', docs.read_text())
if count != 1:
    raise SystemExit("Expected one Read the Docs Python version")

project = Path("pyproject.toml")
before, header, rest = project.read_text().partition("[tool.uv.dependency-groups]\n")
groups, separator, after = rest.partition("\n[")
updated, count = re.subn(r'requires-python = ">=3\.\d+"', f'requires-python = ">={series}"', groups)
if not count or count != groups.count("requires-python"):
    raise SystemExit("Unexpected uv maintenance group requirements")

Path(".python-version").write_text(f"{series}\n")
docs.write_text(build)
project.write_text(before + header + updated + separator + after)

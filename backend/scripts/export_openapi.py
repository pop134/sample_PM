"""Export the OpenAPI schema to ``openapi.json`` (WBS 1.2.4).

Usage:
    python -m scripts.export_openapi [output_path]

Lets the frontend generate a typed client from the committed contract.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from app.main import app


def main() -> None:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("openapi.json")
    out.write_text(json.dumps(app.openapi(), indent=2))
    print(f"Wrote OpenAPI schema to {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()

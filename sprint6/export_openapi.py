"""Export the API's generated OpenAPI document."""
from __future__ import annotations

import json
from pathlib import Path
from src.api.main import app


def main() -> None:
    """Write the live FastAPI schema to docs/openapi.json."""
    docs = Path(__file__).parent / "docs"
    docs.mkdir(exist_ok=True)
    (docs / "openapi.json").write_text(json.dumps(app.openapi(), indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()

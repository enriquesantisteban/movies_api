# app/core/responses.py
from fastapi.responses import JSONResponse
from typing import Any
import json

class PrettyJSONResponse(JSONResponse):
    def render(self, content: Any) -> bytes:  # ✅ use Any
        return json.dumps(
            content,
            ensure_ascii=False,
            indent=2,
            separators=(",", ": ")
        ).encode("utf-8")
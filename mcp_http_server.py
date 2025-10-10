#!/usr/bin/env python3
"""
FastAPI server exposing MCP tools over HTTP and convenient domain routes.

Routes:
- GET  /health
- GET  /tools                      → list tools (MCP-style)
- POST /tools/call                 → { name, arguments }

Domain convenience endpoints (maps to services under src/services):
- GET  /orders                     → ?status=&limit=
- GET  /orders/{order_id}
- GET  /orders/count               → ?status=
- POST /orders/{order_id}/complete → { packed_by, photo_url, video_url }
- POST /orders/complete-all        → { packed_by, photo_url, video_url, max_items }
- POST /orders/{order_id}/items    → { items, summary }
- GET  /profile/packers/{packer_id}
- PATCH /profile/packers/{packer_id} → { username?, email? }
- GET  /notifications              → ?user_id=&limit=
- POST /auth/login-by-email        → { email }
- POST /auth/login                 → { email, password }

Run:
  .venv/bin/python -m uvicorn mcp_http_server:app --host 0.0.0.0 --port 8000
"""
from typing import Any, Dict, Optional
from decimal import Decimal

from fastapi import FastAPI, Body, Query, Path
from fastapi.responses import JSONResponse

from src.server import list_tools, call_tool
from src.services.orders_service import OrdersService
from src.services.auth_service import AuthService
from src.services.profile_service import ProfileService
from src.services.notifications_service import NotificationsService


def _jsonable(obj: Any) -> Any:
    if isinstance(obj, Decimal):
        try:
            return int(obj) if obj % 1 == 0 else float(obj)
        except Exception:
            return float(obj)
    if isinstance(obj, dict):
        return {k: _jsonable(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_jsonable(v) for v in obj]
    return obj


class SafeJSONResponse(JSONResponse):
    def render(self, content: Any) -> bytes:  # type: ignore[override]
        return super().render(_jsonable(content))


app = FastAPI(title="Promodeagro MCP HTTP Server", version="1.0.0")

orders = OrdersService()
auth = AuthService()
profile = ProfileService()
notifications = NotificationsService()


@app.get("/health")
def health() -> JSONResponse:
    return SafeJSONResponse({"ok": True})


@app.get("/tools")
def http_list_tools() -> JSONResponse:
    return SafeJSONResponse({"tools": list_tools()})


@app.post("/tools/call")
def http_call_tool(payload: Dict[str, Any] = Body(...)) -> JSONResponse:
    name = str(payload.get("name", ""))
    arguments = payload.get("arguments") or {}
    result = call_tool(name, arguments)
    return SafeJSONResponse({"content": [{"type": "json", "data": result}]})


# ---------- Domain routes ----------

@app.get("/orders")
def http_orders_list(status: str = Query("unpacked"), limit: int = Query(20, ge=1, le=200)) -> JSONResponse:
    return SafeJSONResponse({"items": orders.list_orders_by_status(status=status, limit=limit)})


# Place the static route before the dynamic route to avoid confusion
@app.get("/orders/count")
def http_orders_count(status: str = Query("unpacked")) -> JSONResponse:
    return SafeJSONResponse({"count": orders.count_orders_by_status(status)})


@app.get("/orders/{order_id}")
def http_orders_get(order_id: str = Path(...)) -> JSONResponse:
    return SafeJSONResponse({"order": orders.get_order(order_id)})


@app.post("/orders/{order_id}/complete")
def http_orders_complete(
    order_id: str = Path(...),
    packed_by: str = Body(""),
    photo_url: str = Body(""),
    video_url: str = Body(""),
) -> JSONResponse:
    return SafeJSONResponse({"order": orders.complete_order(order_id, packed_by, photo_url, video_url)})


@app.post("/orders/complete-all")
def http_orders_complete_all(
    packed_by: str = Body(""),
    photo_url: str = Body(""),
    video_url: str = Body(""),
    max_items: int = Body(100),
) -> JSONResponse:
    return SafeJSONResponse(orders.complete_all_unpacked(packed_by, photo_url, video_url, max_items))


@app.post("/orders/{order_id}/items")
def http_orders_update_items(
    order_id: str = Path(...),
    items: Dict[str, Any] = Body(default=None),
    summary: Dict[str, Any] = Body(default=None),
) -> JSONResponse:
    items_val = items or {}
    if isinstance(items_val, dict) and "items" in items_val and summary is None:
        # support body = { items, summary }
        summary_val = items_val.get("summary") or {}
        items_val = items_val.get("items") or []
    else:
        summary_val = summary or {}
    return SafeJSONResponse({"order": orders.update_order_items(order_id, items_val, summary_val)})


@app.get("/profile/packers/{packer_id}")
def http_profile_get_packer(packer_id: str = Path(...)) -> JSONResponse:
    return SafeJSONResponse({"packer": profile.get_packer(packer_id)})


@app.patch("/profile/packers/{packer_id}")
def http_profile_update_packer(
    packer_id: str = Path(...),
    username: Optional[str] = Body(default=None),
    email: Optional[str] = Body(default=None),
) -> JSONResponse:
    return SafeJSONResponse({"packer": profile.update_packer(packer_id, username, email)})


@app.get("/notifications")
def http_notifications_list(user_id: Optional[str] = Query(default=None), limit: int = Query(50, ge=1, le=200)) -> JSONResponse:
    return SafeJSONResponse({"items": notifications.list_notifications(user_id=user_id, limit=limit)})


@app.post("/auth/login-by-email")
def http_auth_login_by_email(payload: Dict[str, Any] = Body(...)) -> JSONResponse:
    email = str(payload.get("email", ""))
    return SafeJSONResponse({"user": auth.login_by_email(email)})


@app.post("/auth/login")
def http_auth_login(payload: Dict[str, Any] = Body(...)) -> JSONResponse:
    email = str(payload.get("email", ""))
    password = str(payload.get("password", ""))
    return SafeJSONResponse({"user": auth.login_with_password(email, password)})


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("mcp_http_server:app", host="0.0.0.0", port=8000, reload=False)



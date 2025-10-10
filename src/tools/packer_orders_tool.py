"""
MCP Tool: packer-orders
Expose operations for listing and getting orders for packers.
"""
from typing import Any, Dict

from src.services.packer_orders_service import PackerOrdersService


_service = PackerOrdersService()


def packer_list_orders(args: Dict[str, Any]) -> Dict[str, Any]:
    status = str(args.get("status", "unpacked"))
    try:
        limit = int(args.get("limit", 20))
    except Exception:
        limit = 20
    items = _service.list_orders(status=status, limit=limit)
    return {"items": items}


def packer_get_order(args: Dict[str, Any]) -> Dict[str, Any]:
    order_id = str(args.get("order_id", ""))
    order = _service.get_order(order_id=order_id)
    return {"order": order}

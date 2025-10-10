from typing import Any, Dict, List
from src.services.orders_service import OrdersService

_orders = OrdersService()

def orders_list(args: Dict[str, Any]) -> Dict[str, Any]:
    status = str(args.get("status", "unpacked"))
    limit = int(args.get("limit", 20))
    return {"items": _orders.list_orders_by_status(status=status, limit=limit)}

def orders_query_page(args: Dict[str, Any]) -> Dict[str, Any]:
    status = str(args.get("status", "unpacked"))
    limit = int(args.get("limit", 20))
    eks = args.get("last_key") or None
    return _orders.query_orders_page(status=status, limit=limit, eks=eks)

def orders_get(args: Dict[str, Any]) -> Dict[str, Any]:
    order_id = str(args.get("order_id", ""))
    return {"order": _orders.get_order(order_id)}

def orders_count(args: Dict[str, Any]) -> Dict[str, Any]:
    status = str(args.get("status", "unpacked"))
    return {"count": _orders.count_orders_by_status(status)}

def orders_complete(args: Dict[str, Any]) -> Dict[str, Any]:
    order_id = str(args.get("order_id", ""))
    packed_by = str(args.get("packed_by", ""))
    photo_url = str(args.get("photo_url", ""))
    video_url = str(args.get("video_url", ""))
    return {"order": _orders.complete_order(order_id, packed_by, photo_url, video_url)}

def orders_complete_all_unpacked(args: Dict[str, Any]) -> Dict[str, Any]:
    packed_by = str(args.get("packed_by", ""))
    photo_url = str(args.get("photo_url", ""))
    video_url = str(args.get("video_url", ""))
    max_items = int(args.get("max_items", 100))
    return _orders.complete_all_unpacked(packed_by, photo_url, video_url, max_items)

def orders_update_items(args: Dict[str, Any]) -> Dict[str, Any]:
    order_id = str(args.get("order_id", ""))
    items = args.get("items") or []
    summary = args.get("summary") or {}
    return {"order": _orders.update_order_items(order_id, items, summary)}


# -------- Aliases aligned to CLI semantics --------

def orders_browse_unpacked_page(args: Dict[str, Any]) -> Dict[str, Any]:
    limit = int(args.get("limit", 20))
    eks = args.get("last_key") or None
    return _orders.query_orders_page(status="unpacked", limit=limit, eks=eks)


def orders_browse_packed_page(args: Dict[str, Any]) -> Dict[str, Any]:
    limit = int(args.get("limit", 20))
    eks = args.get("last_key") or None
    return _orders.query_orders_page(status="packed", limit=limit, eks=eks)


def orders_list_all_unpacked(args: Dict[str, Any]) -> Dict[str, Any]:
    return {"items": _orders.list_all_orders_by_status("unpacked")}


def orders_list_all_packed(args: Dict[str, Any]) -> Dict[str, Any]:
    return {"items": _orders.list_all_orders_by_status("packed")}


def orders_get_by_id(args: Dict[str, Any]) -> Dict[str, Any]:
    return orders_get(args)


def orders_start_order(args: Dict[str, Any]) -> Dict[str, Any]:
    # Same as completing an order with media
    return orders_complete(args)


def orders_view_completed_details(args: Dict[str, Any]) -> Dict[str, Any]:
    res = orders_get(args)
    order = res.get("order")
    if order and order.get("status") == "packed":
        return res
    return {"order": None}


def orders_start_packing_per_item(args: Dict[str, Any]) -> Dict[str, Any]:
    order_id = str(args.get("order_id", ""))
    items: List[Dict[str, Any]] = list(args.get("items") or [])
    # compute summary if not provided: count availability flags
    summary = args.get("summary")
    if summary is None:
        available = sum(1 for i in items if (isinstance(i, dict) and i.get("availability") == "available"))
        unavailable = sum(1 for i in items if (isinstance(i, dict) and i.get("availability") == "unavailable"))
        summary = {"available": available, "unavailable": unavailable, "total": len(items)}
    updated = _orders.update_order_items(order_id, items, summary)
    # optionally complete now
    if bool(args.get("do_complete", False)):
        packed_by = str(args.get("packed_by", ""))
        photo_url = str(args.get("photo_url", ""))
        video_url = str(args.get("video_url", ""))
        completed = _orders.complete_order(order_id, packed_by, photo_url, video_url)
        return {"order": completed}
    return {"order": updated}


def orders_show_packing_summary(args: Dict[str, Any]) -> Dict[str, Any]:
    # Accept either a full order object or an order_id
    order = args.get("order")
    if not order:
        got = orders_get({"order_id": str(args.get("order_id", ""))})
        order = got.get("order")
    items = (order or {}).get("items") or []
    available_items = []
    unavailable_items = []
    for itm in items:
        if not isinstance(itm, dict):
            continue
        name = itm.get("productName") or itm.get("name") or itm.get("sku") or "(unknown)"
        qty = itm.get("quantity") or itm.get("quantityUnits") or 1
        status = itm.get("availability") or "unknown"
        entry = {"name": name, "qty": qty, "availability": status}
        if status == "available":
            available_items.append(entry)
        elif status == "unavailable":
            unavailable_items.append(entry)
    totals = {
        "available": len(available_items),
        "unavailable": len(unavailable_items),
        "total": len(items),
    }
    return {"available_items": available_items, "unavailable_items": unavailable_items, "totals": totals}

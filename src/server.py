"""
Minimal MCP server registry to expose tools to stdio/http wrappers.
"""
from typing import Any, Dict, List

from src.tools.auth_tool import auth_login_by_email, auth_login_with_password
from src.tools.orders_tool import (
    orders_list,
    orders_query_page,
    orders_get,
    orders_count,
    orders_complete,
    orders_complete_all_unpacked,
    orders_update_items,
    orders_browse_unpacked_page,
    orders_browse_packed_page,
    orders_list_all_unpacked,
    orders_list_all_packed,
    orders_get_by_id,
    orders_start_order,
    orders_view_completed_details,
    orders_start_packing_per_item,
    orders_show_packing_summary,
)
from src.tools.profile_tool import profile_get_packer, profile_update_packer
from src.tools.notifications_tool import notifications_list


TOOLS: Dict[str, Dict[str, Any]] = {
    "auth_login_by_email": {
        "handler": auth_login_by_email,
        "description": "Fetch user by email.",
        "parameters": {"type": "object", "properties": {"email": {"type": "string"}}, "required": ["email"]},
    },
    "auth_login_with_password": {
        "handler": auth_login_with_password,
        "description": "Login with email and password.",
        "parameters": {"type": "object", "properties": {"email": {"type": "string"}, "password": {"type": "string"}}, "required": ["email", "password"]},
    },
    "orders_list": {
        "handler": orders_list,
        "description": "List orders by status.",
        "parameters": {"type": "object", "properties": {"status": {"type": "string"}, "limit": {"type": "integer", "default": 20}} , "required": ["status"]},
    },
    # CLI-aligned aliases
    "orders_browse_unpacked_page": {
        "handler": orders_browse_unpacked_page,
        "description": "Browse unpacked orders (paged)",
        "parameters": {"type": "object", "properties": {"limit": {"type": "integer", "default": 20}, "last_key": {"type": "object"}}},
    },
    "orders_browse_packed_page": {
        "handler": orders_browse_packed_page,
        "description": "Browse packed orders (paged)",
        "parameters": {"type": "object", "properties": {"limit": {"type": "integer", "default": 20}, "last_key": {"type": "object"}}},
    },
    "orders_list_all_unpacked": {
        "handler": orders_list_all_unpacked,
        "description": "List ALL unpacked orders",
        "parameters": {"type": "object"},
    },
    "orders_list_all_packed": {
        "handler": orders_list_all_packed,
        "description": "List ALL packed orders",
        "parameters": {"type": "object"},
    },
    "orders_query_page": {
        "handler": orders_query_page,
        "description": "Query orders page by status.",
        "parameters": {"type": "object", "properties": {"status": {"type": "string"}, "limit": {"type": "integer", "default": 20}, "last_key": {"type": "object"}} , "required": ["status"]},
    },
    "orders_get": {
        "handler": orders_get,
        "description": "Get order by id.",
        "parameters": {"type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"]},
    },
    "orders_get_by_id": {
        "handler": orders_get_by_id,
        "description": "Alias: Get order by id.",
        "parameters": {"type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"]},
    },
    "orders_count": {
        "handler": orders_count,
        "description": "Count orders by status.",
        "parameters": {"type": "object", "properties": {"status": {"type": "string"}}, "required": ["status"]},
    },
    "orders_complete": {
        "handler": orders_complete,
        "description": "Complete an order and attach media URLs.",
        "parameters": {"type": "object", "properties": {"order_id": {"type": "string"}, "packed_by": {"type": "string"}, "photo_url": {"type": "string"}, "video_url": {"type": "string"}}, "required": ["order_id", "packed_by", "photo_url", "video_url"]},
    },
    "orders_start_order": {
        "handler": orders_start_order,
        "description": "Alias: Start order (complete with media)",
        "parameters": {"type": "object", "properties": {"order_id": {"type": "string"}, "packed_by": {"type": "string"}, "photo_url": {"type": "string"}, "video_url": {"type": "string"}}, "required": ["order_id", "packed_by", "photo_url", "video_url"]},
    },
    "orders_view_completed_details": {
        "handler": orders_view_completed_details,
        "description": "View completed order details",
        "parameters": {"type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"]},
    },
    "orders_start_packing_per_item": {
        "handler": orders_start_packing_per_item,
        "description": "Start packing per item with availability flags",
        "parameters": {"type": "object", "properties": {"order_id": {"type": "string"}, "items": {"type": "array"}, "summary": {"type": "object"}, "do_complete": {"type": "boolean"}, "packed_by": {"type": "string"}, "photo_url": {"type": "string"}, "video_url": {"type": "string"}}, "required": ["order_id", "items"]},
    },
    "orders_show_packing_summary": {
        "handler": orders_show_packing_summary,
        "description": "Show packing summary from order or order_id",
        "parameters": {"type": "object", "properties": {"order": {"type": "object"}, "order_id": {"type": "string"}}},
    },
    "orders_complete_all_unpacked": {
        "handler": orders_complete_all_unpacked,
        "description": "Complete all unpacked orders (bulk).",
        "parameters": {"type": "object", "properties": {"packed_by": {"type": "string"}, "photo_url": {"type": "string"}, "video_url": {"type": "string"}, "max_items": {"type": "integer", "default": 100}}, "required": ["packed_by", "photo_url", "video_url"]},
    },
    "orders_update_items": {
        "handler": orders_update_items,
        "description": "Update order items and packing summary.",
        "parameters": {"type": "object", "properties": {"order_id": {"type": "string"}, "items": {"type": "array"}, "summary": {"type": "object"}}, "required": ["order_id", "items", "summary"]},
    },
    "profile_get_packer": {
        "handler": profile_get_packer,
        "description": "Get packer by packer_id.",
        "parameters": {"type": "object", "properties": {"packer_id": {"type": "string"}}, "required": ["packer_id"]},
    },
    "profile_update_packer": {
        "handler": profile_update_packer,
        "description": "Update packer username/email.",
        "parameters": {"type": "object", "properties": {"packer_id": {"type": "string"}, "username": {"type": ["string", "null"]}, "email": {"type": ["string", "null"]}}, "required": ["packer_id"]},
    },
    "notifications_list": {
        "handler": notifications_list,
        "description": "List notifications (optionally by user_id).",
        "parameters": {"type": "object", "properties": {"user_id": {"type": ["string", "null"]}, "limit": {"type": "integer", "default": 50}}},
    },
}


def list_tools() -> List[Dict[str, Any]]:
    result: List[Dict[str, Any]] = []
    for name, meta in TOOLS.items():
        result.append(
            {
                "name": name,
                "description": meta.get("description", ""),
                # MCP expects "inputSchema" for tool schema
                "inputSchema": meta.get("parameters", {"type": "object"}),
            }
        )
    return result


def call_tool(name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
    tool = TOOLS.get(name)
    if not tool:
        raise ValueError(f"Unknown tool: {name}")
    handler = tool["handler"]
    return handler(arguments or {})

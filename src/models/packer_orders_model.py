"""
Model layer for Packer Orders MCP tool.
Define request/response data structures and validation helpers.
"""
from typing import Any, Dict, List, Optional


class ListOrdersRequest:
    def __init__(self, status: str, limit: int = 20) -> None:
        self.status = status
        self.limit = limit


class ListOrdersResponse:
    def __init__(self, items: List[Dict[str, Any]]) -> None:
        self.items = items


class GetOrderRequest:
    def __init__(self, order_id: str) -> None:
        self.order_id = order_id


class GetOrderResponse:
    def __init__(self, order: Optional[Dict[str, Any]]) -> None:
        self.order = order

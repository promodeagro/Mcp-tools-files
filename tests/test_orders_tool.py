from unittest.mock import patch
from src.tools import orders_tool as T

@patch("src.tools.orders_tool.OrdersService")
def test_orders_list(mock_svc):
    mock_svc.return_value.list_orders_by_status.return_value = []
    res = T.orders_list({"status": "unpacked", "limit": 1})
    assert "items" in res

@patch("src.tools.orders_tool.OrdersService")
def test_orders_aliases(mock_svc):
    mock_svc.return_value.query_orders_page.return_value = {"items": [], "last_key": None}
    assert "items" in T.orders_browse_unpacked_page({"limit": 1})
    assert "items" in T.orders_browse_packed_page({"limit": 1})

@patch("src.tools.orders_tool.OrdersService")
def test_orders_show_packing_summary(mock_svc):
    res = T.orders_show_packing_summary({"order": {"items": [{"availability": "available", "quantity": 1}]}})
    assert "totals" in res

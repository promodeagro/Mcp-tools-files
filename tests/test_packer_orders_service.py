from unittest.mock import patch
from src.services.packer_orders_service import PackerOrdersService

def test_list_orders_returns_list():
    svc = PackerOrdersService()
    items = svc.list_orders(status="unpacked", limit=1)
    assert isinstance(items, list)

def test_get_order_returns_optional():
    svc = PackerOrdersService()
    order = svc.get_order(order_id="id1")
    assert order is None or isinstance(order, dict)

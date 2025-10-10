from unittest.mock import MagicMock, patch
from src.services.orders_service import OrdersService

@patch("src.services.orders_service.boto3")
def test_list_orders_by_status_returns_list(mock_boto3):
    svc = OrdersService()
    client = MagicMock()
    mock_boto3.client.return_value = client
    client.query.return_value = {"Items": []}
    assert isinstance(svc.list_orders_by_status("unpacked"), list)

@patch("src.services.orders_service.boto3")
def test_get_order_optional(mock_boto3):
    svc = OrdersService()
    client = MagicMock()
    mock_boto3.client.return_value = client
    client.get_item.return_value = {"Item": None}
    assert svc.get_order("id1") is None

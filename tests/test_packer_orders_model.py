from src.models.packer_orders_model import ListOrdersRequest, GetOrderRequest

def test_list_orders_request_defaults():
    req = ListOrdersRequest(status="unpacked")
    assert req.status == "unpacked"
    assert req.limit == 20

def test_get_order_request():
    req = GetOrderRequest(order_id="abc")
    assert req.order_id == "abc"

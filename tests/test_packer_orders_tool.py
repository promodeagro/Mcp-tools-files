from src.tools.packer_orders_tool import packer_list_orders, packer_get_order

def test_tool_list_orders_runs():
    res = packer_list_orders({"status": "unpacked", "limit": 1})
    assert "items" in res


def test_tool_get_order_runs():
    res = packer_get_order({"order_id": "id1"})
    assert "order" in res

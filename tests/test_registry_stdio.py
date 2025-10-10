from src.server import list_tools

def test_list_tools_contains_orders():
    names = {t["name"] for t in list_tools()}
    assert "orders_list" in names

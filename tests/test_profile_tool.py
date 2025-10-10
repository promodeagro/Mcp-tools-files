from unittest.mock import patch
from src.tools.profile_tool import profile_get_by_id, profile_update

@patch("src.tools.profile_tool.ProfileService")
def test_profile_get(mock_svc):
    mock_svc.return_value.get_packer.return_value = {"packer_id": "p1"}
    res = profile_get_by_id({"packer_id": "p1"})
    assert "packer" in res

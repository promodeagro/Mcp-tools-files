from unittest.mock import MagicMock, patch
from src.services.profile_service import ProfileService

@patch("src.services.profile_service.boto3")
def test_get_packer_optional(mock_boto3):
    svc = ProfileService()
    client = MagicMock()
    mock_boto3.client.return_value = client
    client.get_item.return_value = {"Item": None}
    assert svc.get_packer("p1") is None

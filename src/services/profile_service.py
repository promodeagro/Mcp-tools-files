from typing import Any, Dict, Optional
import os
import boto3
from boto3.dynamodb.types import TypeDeserializer


class ProfileService:
    def __init__(self) -> None:
        region = os.getenv("AWS_REGION", os.getenv("AWS_DEFAULT_REGION", "ap-south-1"))
        self._region = region
        self.deserializer = TypeDeserializer()
        self.packers_table = os.getenv("PACKERS_TABLE", "dev-promodeagro-admin-PackersTable")

    def _unmarshal(self, item: Dict[str, Any]) -> Dict[str, Any]:
        return {k: self.deserializer.deserialize(v) for k, v in item.items()}

    def _client(self):
        return boto3.client("dynamodb", region_name=self._region)

    def get_packer(self, packer_id: str) -> Optional[Dict[str, Any]]:
        resp = self._client().get_item(TableName=self.packers_table, Key={"packer_id": {"S": packer_id}})
        item = resp.get("Item")
        return self._unmarshal(item) if item else None

    def update_packer(self, packer_id: str, username: Optional[str], email: Optional[str]) -> Dict[str, Any]:
        updates = []
        names: Dict[str, str] = {}
        vals: Dict[str, Any] = {}
        if username:
            updates.append("#un = :un")
            names["#un"] = "username"
            vals[":un"] = {"S": username}
        if email:
            updates.append("#em = :em")
            names["#em"] = "email"
            vals[":em"] = {"S": email}
        expr = "SET " + ", ".join(updates) if updates else "SET dummy = :d"
        if not updates:
            vals[":d"] = {"S": "noop"}
        self._client().update_item(
            TableName=self.packers_table,
            Key={"packer_id": {"S": packer_id}},
            UpdateExpression=expr,
            ExpressionAttributeNames=names if names else None,  # type: ignore[arg-type]
            ExpressionAttributeValues=vals if vals else None,  # type: ignore[arg-type]
        )
        return self.get_packer(packer_id) or {"packer_id": packer_id}

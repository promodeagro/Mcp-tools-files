"""
Service layer for Packer Orders MCP tool.
Connects to DynamoDB using boto3 and returns JSON-like Python objects.
"""
from typing import Any, Dict, List, Optional
import os

import boto3
from boto3.dynamodb.types import TypeDeserializer


class PackerOrdersService:
    def __init__(self) -> None:
        region = os.getenv("AWS_REGION", os.getenv("AWS_DEFAULT_REGION", "ap-south-1"))
        self.ddb = boto3.client("dynamodb", region_name=region)
        self.deserializer = TypeDeserializer()
        # Table names can be overridden via env; defaults align with dev environment
        self.orders_table = os.getenv("ORDERS_TABLE", "dev-promodeagro-admin-OrdersTable")

    def _unmarshal(self, item: Dict[str, Any]) -> Dict[str, Any]:
        return {k: self.deserializer.deserialize(v) for k, v in item.items()}

    def list_orders(self, status: str, limit: int = 20) -> List[Dict[str, Any]]:
        # Queries the GSI "statusCreatedAtIndex" sorted by createdAt desc
        resp = self.ddb.query(
            TableName=self.orders_table,
            IndexName="statusCreatedAtIndex",
            KeyConditionExpression="#s = :status",
            ExpressionAttributeNames={"#s": "status"},
            ExpressionAttributeValues={":status": {"S": status}},
            ScanIndexForward=False,
            Limit=limit,
        )
        items = resp.get("Items", [])
        return [self._unmarshal(i) for i in items]

    def get_order(self, order_id: str) -> Optional[Dict[str, Any]]:
        resp = self.ddb.get_item(
            TableName=self.orders_table,
            Key={"id": {"S": order_id}},
        )
        item = resp.get("Item")
        return self._unmarshal(item) if item else None

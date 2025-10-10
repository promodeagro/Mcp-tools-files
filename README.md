E-commerce MCP Server (Promodeagro) – Production Guide

Overview
- Purpose: Provide Model Context Protocol (MCP) tools and HTTP APIs for packer workflows: Auth, Orders, Profile, Notifications
- Sources:
  - CLI (operator): Scripts/actors/promodeagro_packer_cli.py
  - MCP stdio server: mcp_stdio_server.py
  - HTTP server (FastAPI): mcp_http_server.py
  - Tool registry: src/server.py
  - Domain services: src/services/* (DynamoDB)
  - Tools: src/tools/*

Key Features
- Real DynamoDB integration (boto3)
- MCP stdio support: initialize, tools/list, tools/call
- FastAPI HTTP endpoints mirroring MCP tools
- Decimal-safe JSON responses
- Complete pytest suite (unit-level with mocks)

Architecture
- scripts
  - Scripts/actors/promodeagro_packer_cli.py: menu-driven CLI for human operators
- src
  - src/services: DynamoDB-backed service classes (Auth, Orders, Profile, Notifications)
  - src/tools: MCP tool functions wrapping services
  - src/server.py: tool registry for MCP stdio/HTTP servers
- servers
  - mcp_stdio_server.py: stdin/stdout JSON-RPC; used by Cursor MCP
  - mcp_http_server.py: FastAPI HTTP server for APIs and MCP compatibility
- tests
  - tests/*.py: pytest with boto3/services mocked

Prerequisites
- Linux/macOS
- Python 3.12+
- AWS credentials (profile or env)

Environment & Dependencies
Using uv virtualenv (recommended)
1) Create venv
   uv venv
   source .venv/bin/activate

2) Install dependencies (managed via pyproject.toml)
   uv add fastapi uvicorn boto3 pyyaml rich bcrypt
   uv add --dev pytest

3) Verify environment
   which python          # should be project .venv
   .venv/bin/python -V

AWS Configuration
- Supported methods: env vars, shared credentials/profile, or IAM role
- Common environment variables:
  - AWS_REGION or AWS_DEFAULT_REGION (default ap-south-1)
  - AWS_PROFILE (if using named profile)
  - USERS_TABLE (default dev-promodeagro-admin-promodeagroUsers)
  - ORDERS_TABLE (default dev-promodeagro-admin-OrdersTable)
  - PACKERS_TABLE (default dev-promodeagro-admin-PackersTable)
  - NOTIFICATIONS_TABLE (default dev-promodeagro-admin-notificationsTable)

Examples
 export AWS_REGION=ap-south-1
 export AWS_PROFILE=default

Local Development
Run HTTP server (preferred during development)
- .venv/bin/python -m uvicorn mcp_http_server:app --host 0.0.0.0 --port 8000

Health & discovery
- curl http://localhost:8000/health
- curl http://localhost:8000/tools

Key endpoints (read-only)
- List orders: GET /orders?status=unpacked&limit=20
- Count orders: GET /orders/count?status=unpacked
- Get order: GET /orders/{order_id}
- Login by email: POST /auth/login-by-email {"email":"name@example.com"}
- Notifications: GET /notifications?limit=50[&user_id=...]

Write endpoints (use carefully)
- Update order items: POST /orders/{order_id}/items {"items": [...], "summary": {...}}
- Complete order: POST /orders/{order_id}/complete {"packed_by":"...","photo_url":"...","video_url":"..."}
- Bulk complete unpacked: POST /orders/complete-all {"packed_by":"...","photo_url":"...","video_url":"...","max_items":100}
- Update packer: PATCH /profile/packers/{packer_id} {"username":"...","email":"..."}

MCP Stdio Server (Cursor Integration)
- Server: mcp_stdio_server.py
- Protocol methods: initialize, tools/list, tools/call
- Local verification:
  echo '{"jsonrpc":"2.0","id":0,"method":"initialize","params":{}}' | .venv/bin/python mcp_stdio_server.py
  echo '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}' | .venv/bin/python mcp_stdio_server.py

Cursor Configuration
Option A: Workspace config
- Create .cursor/mcp.json with:
  {
    "mcpServers": {
      "promodeagro-mcp": {
        "command": "/absolute/path/to/.venv/bin/python",
        "args": ["/absolute/path/to/mcp_stdio_server.py"],
        "env": {}
      }
    }
  }
Then reload Cursor window and enable the server in Settings → MCP.

Option B: Global config (~/.cursor/mcp.json)
- Same structure as above; ensure only one entry is active to avoid conflicts.

Tool Registry
- src/server.py provides the catalog of tools returned by tools/list (inputSchema is included for each tool)
- Orders domain includes convenient aliases matching the CLI menus (browse paged, list-all, start packing, show summary, etc.)

Testing
- Unit tests (mocked):
  .venv/bin/python -m pytest -q
- Coverage of key modules:
  - Services: src/services/* (boto3 mocked)
  - Tools: src/tools/* (services mocked)
  - Registry shape: src/server.py

Production Checklist
- Security
  - Use IAM roles/least privilege for DynamoDB tables
  - Never log credentials or secrets
  - Validate all external inputs on HTTP endpoints
  - Ensure CORS is set appropriately if exposing publicly (add FastAPI middleware if needed)
- Reliability
  - Health endpoint: /health
  - Use retries/backoff for critical DynamoDB calls (extend services as needed)
  - Monitor latency and error rates
- Observability
  - Integrate logging to stdout (container-friendly)
  - Add request IDs/correlation IDs in reverse proxy if needed
- Performance
  - Paginate DynamoDB queries using GSI and ExclusiveStartKey
  - Avoid large payloads; prefer paged endpoints

Deployment
- Build a container image (example Dockerfile provided, adjust as needed)
- Required runtime env vars: AWS credentials, region, and table names
- Expose port 8000 (HTTP). For MCP stdio, the process runs as a child of the IDE/host.

Quick Docker run (example)
 docker build -t promodeagro-mcp:latest .
 docker run --rm -e AWS_REGION=ap-south-1 -p 8000:8000 promodeagro-mcp:latest \
   .venv/bin/python -m uvicorn mcp_http_server:app --host 0.0.0.0 --port 8000

CLI Usage (Operator)
- Run the interactive CLI (uses DynamoDB directly):
  .venv/bin/python Scripts/actors/promodeagro_packer_cli.py

Common Issues & Fixes
- Cursor shows MCP server but no tools:
  - Verify tools/list locally (see MCP Stdio Server section)
  - Ensure .cursor/mcp.json or ~/.cursor/mcp.json points to correct .venv and script
  - Reload Cursor window; disable/enable server
- JSON Decimal serialization errors:
  - Both stdio and HTTP servers convert Decimal to int/float
- 422 on HTTP POST auth endpoints:
  - Ensure body is JSON object (e.g., {"email":"..."}) and header Content-Type: application/json

Directory Layout
- Scripts/actors/         # CLI for operators
- src/
  - services/             # DynamoDB services (boto3)
  - tools/                # MCP tools wrapping services
  - server.py             # Tool registry
- tests/                  # Pytest suites
- mcp_stdio_server.py     # MCP stdio server
- mcp_http_server.py      # FastAPI HTTP server
- pyproject.toml          # Dependencies (managed by uv)

License
- MIT (see LICENSE)



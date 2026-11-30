"""AWS_IAM request signing for RIS -> Mays Orders (execution-role credentials)."""
from __future__ import annotations

import os
from typing import Any, Dict


def sign_execute_api_request(method: str, url: str, headers: Dict[str, str],
                             body: Any, _timeout: float) -> Dict[str, str]:
    """Return SigV4 headers using Lambda execution-role credentials only."""
    import boto3
    from botocore.auth import SigV4Auth
    from botocore.awsrequest import AWSRequest

    credentials = boto3.Session().get_credentials()
    if credentials is None:
        raise RuntimeError("RIS service credentials unavailable")
    region = os.environ.get("ORDERS_AWS_REGION") or os.environ.get("AWS_REGION")
    if not region:
        raise RuntimeError("Orders SigV4 region is not configured")
    request_body = body
    if body is not None:
        import json
        # Match RealMaysOrdersAdapter._default_request byte-for-byte; SigV4
        # signs the transmitted payload hash, not the canonical assertion JSON.
        request_body = json.dumps(body).encode("utf-8")
    request = AWSRequest(method=method, url=url, data=request_body, headers=dict(headers))
    SigV4Auth(credentials.get_frozen_credentials(), "execute-api", region).add_auth(request)
    return dict(request.headers.items())

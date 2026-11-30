"""Synthetic resolver and RIS-MO-OWNER/1 assertion creation.

Production resolver/key providers are deliberately not configured here. Callers
must inject approved implementations; absent identity or signer fails closed.
"""
from __future__ import annotations

import base64
import hashlib
import json
import secrets
import time
from typing import Any, Mapping

SCHEMA = "RIS-MO-OWNER/1"
_SHA256_DIGEST_INFO = bytes.fromhex("3031300d060960864801650304020105000420")


class OwnerResolutionError(ValueError):
    pass


class SyntheticOwnerResolver:
    """Exact-match, explicitly injected test mapping; never reads user/body IDs."""

    version = "RIS-MO-RESOLVER/1"

    def __init__(self, mappings: Mapping[tuple[str, str], Mapping[str, str]]):
        self._mappings = {key: dict(value) for key, value in mappings.items()}

    def resolve(self, *, issuer: str, subject: str) -> dict[str, str]:
        result = self._mappings.get((issuer, subject))
        if not result or not all(isinstance(result.get(k), str) and result[k]
                                 for k in ("ownerId", "consumerId", "tenantId")):
            raise OwnerResolutionError("verified synthetic identity mapping missing")
        return {"resolverVersion": self.version, **result}

    def bind_work_item(self, work_item: Mapping[str, Any]) -> dict[str, Any]:
        """Admission-time versioned binding; caller supplies verified claims only."""
        source_issuer, subject = work_item.get("issuer"), work_item.get("userId")
        if not isinstance(source_issuer, str) or not isinstance(subject, str):
            raise OwnerResolutionError("verified ingress identity missing")
        resolved = self.resolve(issuer=source_issuer, subject=subject)
        if resolved["tenantId"] != work_item.get("tenantId"):
            raise OwnerResolutionError("verified tenant does not match resolver binding")
        return {key: resolved[key] for key in
                ("resolverVersion", "ownerId", "consumerId", "tenantId")}


def bind_owner_resolution(work_item: dict[str, Any],
                          resolver: SyntheticOwnerResolver) -> dict[str, Any]:
    """Attach admission-time result to a newly built canonical WorkItem."""
    if "ownerResolution" in work_item:
        raise OwnerResolutionError("ownerResolution is server-owned and already present")
    bound = dict(work_item)
    bound["ownerResolution"] = resolver.bind_work_item(bound)
    return bound


def canonical_request_digest(operation: str, body: Mapping[str, Any]) -> str:
    envelope = {"schema": SCHEMA, "operation": operation, "body": body}
    wire = json.dumps(envelope, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")
    return hashlib.sha256(wire).hexdigest()


def _b64(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")


def sign_rs256(signing_input: bytes, private_jwk: Mapping[str, str]) -> bytes:
    if private_jwk.get("kty") != "RSA" or private_jwk.get("alg") != "RS256":
        raise ValueError("only explicitly configured RSA/RS256 signing keys are supported")
    decode = lambda field: int.from_bytes(base64.urlsafe_b64decode(
        private_jwk[field] + "=" * (-len(private_jwk[field]) % 4)), "big")
    n, d = decode("n"), decode("d")
    size = (n.bit_length() + 7) // 8
    digest_info = _SHA256_DIGEST_INFO + hashlib.sha256(signing_input).digest()
    padding_size = size - len(digest_info) - 3
    if size < 256 or padding_size < 8:
        raise ValueError("RSA signing key is below 2048-bit minimum")
    encoded = b"\x00\x01" + b"\xff" * padding_size + b"\x00" + digest_info
    return pow(int.from_bytes(encoded, "big"), d, n).to_bytes(size, "big")


def create_owner_assertion(*, resolver: SyntheticOwnerResolver,
                           verified_source_identity: Mapping[str, str],
                           private_jwk: Mapping[str, str], issuer: str,
                           audience: str, actor_id: str, operation: str,
                           order_id: str, work_id: str, idempotency_key: str,
                           body: Mapping[str, Any], now: int | None = None,
                           lifetime: int = 90) -> str:
    """Create short-lived assertion; input identity must be verified at ingress."""
    if not (1 <= lifetime <= 120):
        raise ValueError("assertion lifetime must be 1..120 seconds")
    source_issuer = verified_source_identity.get("iss")
    subject = verified_source_identity.get("sub")
    if not isinstance(source_issuer, str) or not isinstance(subject, str):
        raise OwnerResolutionError("verified ingress identity missing")
    resolved = resolver.resolve(issuer=source_issuer, subject=subject)
    instant = int(time.time()) if now is None else now
    header = {"alg": "RS256", "kid": private_jwk.get("kid"), "typ": "JWT"}
    claims = {
        "schema": SCHEMA, "iss": issuer, "aud": audience,
        "ownerType": "user", "ownerId": resolved["ownerId"],
        "consumerId": resolved["consumerId"], "tenantId": resolved["tenantId"],
        "actorType": "service", "actorId": actor_id,
        "operation": operation, "orderId": order_id, "workId": work_id,
        "idempotencyKey": idempotency_key,
        "requestDigest": canonical_request_digest(operation, body),
        "resolverVersion": resolved["resolverVersion"],
        "iat": instant, "nbf": instant, "exp": instant + lifetime,
        "jti": secrets.token_urlsafe(24),
    }
    head = _b64(json.dumps(header, sort_keys=True, separators=(",", ":")).encode())
    payload = _b64(json.dumps(claims, sort_keys=True, separators=(",", ":"),
                              ensure_ascii=False, allow_nan=False).encode())
    signed = f"{head}.{payload}".encode("ascii")
    return f"{head}.{payload}.{_b64(sign_rs256(signed, private_jwk))}"


class OwnerAssertionProvider:
    """Adapter callback; resolver and test/private signer are explicit inputs."""

    def __init__(self, *, resolver: SyntheticOwnerResolver,
                 private_jwk: Mapping[str, str], issuer: str, audience: str,
                 actor_id: str, clock=time.time):
        self._resolver, self._key = resolver, dict(private_jwk)
        self._issuer, self._audience, self._actor_id = issuer, audience, actor_id
        self._clock = clock

    def __call__(self, *, work_item: Mapping[str, Any], operation: str,
                 body: Mapping[str, Any], order_id: str | None,
                 idempotency_key: str | None) -> str:
        source = {"iss": work_item.get("issuer"), "sub": work_item.get("userId")}
        if not isinstance(order_id, str) or not isinstance(idempotency_key, str):
            raise OwnerResolutionError("order/work idempotency binding missing")
        bound = work_item.get("ownerResolution")
        expected = self._resolver.bind_work_item(work_item)
        if not isinstance(bound, Mapping) or dict(bound) != expected:
            raise OwnerResolutionError("missing, stale, or altered admission-time owner binding")
        return create_owner_assertion(
            resolver=self._resolver, verified_source_identity=source,
            private_jwk=self._key, issuer=self._issuer, audience=self._audience,
            actor_id=self._actor_id, operation=operation, order_id=order_id,
            work_id=str(work_item.get("workId") or ""),
            idempotency_key=idempotency_key, body=body, now=int(self._clock()),
        )

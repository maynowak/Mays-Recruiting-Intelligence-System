"""Run one local test command with external network access blocked."""

from __future__ import annotations

import argparse
import ipaddress
import json
import os
import secrets
import socket
import sys
import unittest


def install_network_guard() -> None:
    original_getaddrinfo = socket.getaddrinfo
    original_connect = socket.socket.connect
    original_connect_ex = socket.socket.connect_ex

    def loopback(host: object) -> bool:
        value = host.decode("ascii", "ignore") if isinstance(host, bytes) else str(host)
        if value.lower() == "localhost":
            return True
        try:
            return ipaddress.ip_address(value.split("%", 1)[0]).is_loopback
        except ValueError:
            return False

    def guarded_getaddrinfo(host: object, *args: object, **kwargs: object):
        if not loopback(host):
            raise OSError("Unified QA guard blocked non-loopback DNS access")
        return original_getaddrinfo(host, *args, **kwargs)

    def guarded_connect(sock: socket.socket, address: object):
        if isinstance(address, tuple) and address and not loopback(address[0]):
            raise OSError("Unified QA guard blocked non-loopback socket access")
        return original_connect(sock, address)

    def guarded_connect_ex(sock: socket.socket, address: object):
        if isinstance(address, tuple) and address and not loopback(address[0]):
            raise OSError("Unified QA guard blocked non-loopback socket access")
        return original_connect_ex(sock, address)

    socket.getaddrinfo = guarded_getaddrinfo
    socket.socket.connect = guarded_connect
    socket.socket.connect_ex = guarded_connect_ex


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pytest", action="store_true")
    parser.add_argument("--unittest-start")
    parser.add_argument("--unittest-top-level")
    parser.add_argument("--unittest-module")
    parser.add_argument("arguments", nargs=argparse.REMAINDER)
    args, extra = parser.parse_known_args()
    install_network_guard()

    if args.pytest:
        import pytest
        pytest_args = [*args.arguments, *extra]
        if pytest_args and pytest_args[0] == "--":
            pytest_args = pytest_args[1:]
        # The test-runner process, not the installer parent, creates the
        # ephemeral activation token/key. Only unhashed bindings cross the
        # process boundary; the pytest plugin re-derives and verifies them.
        raw_bindings = os.environ.pop("RIS_TEST_BOOTSTRAP_BINDINGS", None)
        if raw_bindings is not None:
            if ("RIS_TEST_BOOTSTRAP_ATTESTATION" in os.environ
                    or "RIS_TEST_BOOTSTRAP_KEY" in os.environ):
                raise RuntimeError("ambient bootstrap authority is forbidden")
            try:
                bindings = json.loads(raw_bindings)
                if not isinstance(bindings, dict):
                    raise ValueError("bindings must be an object")
                from installer.privacy_test_bootstrap import sign_attestation
                key = secrets.token_bytes(32)
                token = sign_attestation(
                    bindings, key, test_pid=os.getpid())
                os.environ["RIS_TEST_BOOTSTRAP_ATTESTATION"] = json.dumps(
                    token, sort_keys=True, separators=(",", ":"))
                os.environ["RIS_TEST_BOOTSTRAP_KEY"] = key.hex()
            except (ValueError, TypeError, json.JSONDecodeError) as exc:
                raise RuntimeError("could not create isolated test activation") from exc
        try:
            return int(pytest.main(pytest_args))
        finally:
            for name in ("RIS_TEST_BOOTSTRAP_BINDINGS",
                         "RIS_TEST_BOOTSTRAP_ATTESTATION",
                         "RIS_TEST_BOOTSTRAP_KEY"):
                os.environ.pop(name, None)
    if args.unittest_module:
        suite = unittest.defaultTestLoader.loadTestsFromName(args.unittest_module)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1
    if args.unittest_start:
        suite = unittest.defaultTestLoader.discover(
            args.unittest_start,
            top_level_dir=args.unittest_top_level,
        )
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1
    parser.error("choose --pytest or --unittest-start")
    return 2


if __name__ == "__main__":
    sys.exit(main())

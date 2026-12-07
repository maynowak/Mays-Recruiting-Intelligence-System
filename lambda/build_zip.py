#!/usr/bin/env python3
"""
Build script for Lambda deployment package.

This script creates a deployment package for AWS Lambda.
"""

import os
import sys
import zipfile
import argparse
import re
from pathlib import Path


def build_zip(source_dir: str, output_file: str, include_files: bool = True):
    """
    Build a Lambda deployment package.
    
    Args:
        source_dir: Directory containing source code
        output_file: Output zip file path
        include_files: Whether to include non-Python files
    """
    source_path = Path(source_dir)
    output_path = Path(output_file)
    
    if not source_path.exists():
        print(f"Error: Source directory {source_dir} does not exist")
        sys.exit(1)
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        for file_path in source_path.rglob('*'):
            if file_path.is_file():
                relative_path = file_path.relative_to(source_path)
                
                # Skip __pycache__ and .pyc files
                if '__pycache__' in str(file_path) or file_path.suffix == '.pyc':
                    continue
                
                # Include files if requested, or always include Python files
                if file_path.suffix in ['.py', '.txt', '.md', 'requirements.txt'] or include_files:
                    zf.write(file_path, relative_path)
                    print(f"Added: {relative_path}")
    
    print(f"\nCreated deployment package: {output_file}")
    print(f"Size: {output_path.stat().st_size / 1024:.2f} KB")


def validate_package(zip_path: str) -> bool:
    """
    Validate the deployment package.
    
    Args:
        zip_path: Path to the zip file
        
    Returns:
        True if valid, False otherwise
    """
    path = Path(zip_path)
    
    if not path.exists():
        print(f"Error: File {zip_path} does not exist")
        return False
    
    with zipfile.ZipFile(path, 'r') as zf:
        # Check for required files
        files = zf.namelist()
        print(f"Package contains {len(files)} files")
        
        # Check for common structure
        if 'handler.py' not in files:
            print("Warning: handler.py not found in package")
        
        return True


def main():
    parser = argparse.ArgumentParser(description='Build Lambda deployment package')
    parser.add_argument('--source', '-s', default='lambda',
                        help='Source directory (default: lambda)')
    parser.add_argument('--output', '-o', default='lambda.zip',
                        help='Output zip file (default: lambda.zip)')
    parser.add_argument('--validate', '-v', action='store_true',
                        help='Validate the built package')
    parser.add_argument('--bundle', choices=['agent', 'analysis', 'reader', 'health', 'all'],
                        default=None,
                        help='Deterministic RIS bundle(s): agent -> terraform/lambda.zip, '
                             'analysis -> terraform/analysis-lambda.zip, '
                              'reader -> lambda/dist/orders-reader.zip, '
                              'health -> health writer and publisher, all -> all bundles. '
                             'Impliziert validen, reproduzierbaren Inhalt (s. build_bundle).')

    args = parser.parse_args()

    if args.bundle in ("agent", "all"):
        info = build_agent_bundle()
        print(f"Built agent bundle: {info['output']} "
              f"({info['files']} files, sha256 {info['sha256'][:16]}...)")
    if args.bundle in ("analysis", "all"):
        info = build_analysis_bundle()
        print(f"Built analysis bundle: {info['output']} "
              f"({info['files']} files, sha256 {info['sha256'][:16]}...)")
    if args.bundle in ("reader", "all"):
        info = build_reader_bundle()
        print(f"Built reader bundle: {info['output']} "
              f"({info['files']} files, sha256 {info['sha256'][:16]}...)")
    if args.bundle in ("health", "all"):
        for label, builder in (("health writer", build_health_writer_bundle),
                               ("health publisher", build_health_publisher_bundle)):
            info = builder()
            print(f"Built {label} bundle: {info['output']} "
                  f"({info['files']} files, sha256 {info['sha256'][:16]}...)")
    if args.bundle is None:
        build_zip(args.source, args.output)

        if args.validate:
            if not validate_package(args.output):
                sys.exit(1)


# ---------------------------------------------------------------------------
# Deterministische RIS-Bundles (Lifecycle-Vertrag).
#
# Vertrag:
#   gleiche Quelle -> identische Bytes -> identischer source_code_hash
#                    -> Terraform no-op
#   geaenderte Quelle -> anderer Hash -> Lambda-Update im Plan
#
# Mittel: sortierte Eintraege, fixierte Timestamps/Permissions, klarer
# Ausschluss-Satz (kein .git, kein Cache, kein Bytecode, keine Tests).
# Beweis: tests/test_lambda_packaging.py (A–G).
# ---------------------------------------------------------------------------

#: Fixer Zip-Timestamp (Reproduzierbarkeit statt Build-Zeit).
FIXED_ZIP_DATE = (1980, 1, 1, 0, 0, 0)

#: Nur Python-Module gehoeren ins Runtime-Bundle (keine Docs/Specs/Artefakte;
#: entspricht dem bewiesenen Live-Inhalt).
ALLOWED_SUFFIXES = (".py",)

#: Pfade/Arten, die NIE in ein Bundle gehoeren.
EXCLUDED_PARTS = ("__pycache__", ".git", ".pytest_cache", ".DS_Store")
EXCLUDED_SUFFIXES = (".pyc", ".pyo")

#: Bewiesenes Agent-Layout (Einstieg handler.lambda_handler am Root).
AGENT_FILES = ["lambda/handler.py", "lambda/documents.py",
               "lambda/dispatch_ingress.py"]
AGENT_DIRS = ["agents", "jobsearch"]

#: Reader-Layout (Einstieg orders_reader.handler am Root).
READER_FILES = [
    "lambda/orders_reader.py",
    "agents/transport/order_transport.py",
    "agents/orders/agent_order.py",
    # Flat bundle module: the reader gate uses the same entitlement decision
    # as worker/dispatch. worker_authorization only imports stdlib.
    "agents/ecosystem/worker_authorization.py",
    "agents/runtime/upgrade_maintenance.py",
]


def _collect(repo_root: Path, rel_paths) -> list:
    """Dateien einsammeln: sortiert, ohne Ausschluesse (relativ zu repo_root)."""
    collected = []
    for rel in rel_paths:
        path = repo_root / rel
        if path.is_file():
            collected.append(rel)
        elif path.is_dir():
            for file_path in sorted(path.rglob("*")):
                if not file_path.is_file():
                    continue
                rel_file = file_path.relative_to(repo_root).as_posix()
                if file_path.suffix not in ALLOWED_SUFFIXES:
                    continue
                if any(part in file_path.parts for part in EXCLUDED_PARTS):
                    continue
                if file_path.suffix in EXCLUDED_SUFFIXES:
                    continue
                collected.append(rel_file)
    return sorted(set(collected))


def build_bundle(repo_root, files: list, arcname_fn, output: str) -> dict:
    """Deterministisches Bundle bauen. Gibt {output, files, sha256} zurueck."""
    import hashlib

    repo_root = Path(repo_root)
    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    entries = sorted((f, arcname_fn(f)) for f in files)
    # Stored entries avoid host-library-dependent DEFLATE streams. The source
    # bundles are small enough that uncompressed ZIPs remain well within the
    # Lambda package limits, while the complete artifact becomes byte-stable
    # across zlib implementations (e.g. zlib-ng on Windows vs zlib on Ubuntu).
    with zipfile.ZipFile(output_path, "w", zipfile.ZIP_STORED) as archive:
        for source_rel, arcname in entries:
            arcname = _safe_archive_name(arcname)
            # Git checkouts on Windows may contain CRLF while Unix checkouts
            # contain LF (and autocrlf can leave a single worktree mixed).
            # Canonicalize Python source bytes so identical Git inputs produce
            # identical Lambda artifacts regardless of the build host.
            data = (repo_root / source_rel).read_bytes().replace(b"\r\n", b"\n")
            info = zipfile.ZipInfo(arcname, date_time=FIXED_ZIP_DATE)
            # zipfile otherwise writes platform-dependent create_system
            # values (3 on Unix, 0 on Windows) into each central-directory
            # entry. Use the historical DOS creator marker everywhere.
            info.create_system = 0
            info.compress_type = zipfile.ZIP_STORED
            info.external_attr = (0o644 << 16)
            archive.writestr(info, data)

    digest = hashlib.sha256(output_path.read_bytes()).hexdigest()
    return {"output": str(output_path), "files": len(entries), "sha256": digest}


def _safe_archive_name(arcname: str) -> str:
    """Return a normalized relative ZIP name or reject traversal.

    Archive names are always POSIX paths, even when packaging runs on Windows.
    Rejecting traversal instead of silently normalizing it prevents a caller
    supplied ``arcname_fn`` from creating ambiguous or escaping entries.
    """
    name = str(arcname).replace("\\", "/")
    if (not name or name.startswith("/")
            or re.match(r"^[A-Za-z]:/", name)
            or any(part in ("", ".", "..") for part in name.split("/"))):
        raise ValueError(f"unsafe archive path: {arcname!r}")
    return name


def build_agent_bundle(repo_root: str = ".") -> dict:
    """Agent-Bundle (handler.py + documents.py + agents/ + jobsearch/) -> terraform/lambda.zip."""
    repo = Path(repo_root)
    files = _collect(repo, AGENT_FILES + AGENT_DIRS)

    def arcname(source_rel: str) -> str:
        if source_rel.startswith("lambda/"):
            return source_rel[len("lambda/"):]
        return source_rel

    return build_bundle(repo, files, arcname,
                        str(repo / "terraform" / "lambda.zip"))


def build_analysis_bundle(repo_root: str = ".") -> dict:
    """Dedicated analysis bundle -> terraform/analysis-lambda.zip.

    Contains only the analysis runner plus its agent/jobsearch modules, so the
    shared agent bundle and the shared worker function stay unchanged.
    """
    repo = Path(repo_root)
    files = _collect(repo, ["lambda/analysis_runner.py"] + AGENT_DIRS)

    def arcname(source_rel: str) -> str:
        if source_rel.startswith("lambda/"):
            return source_rel[len("lambda/"):]
        return source_rel

    return build_bundle(repo, files, arcname,
                        str(repo / "terraform" / "analysis-lambda.zip"))


def _reader_arcname(source_rel: str) -> str:
    if source_rel.replace("\\", "/") == "lambda/orders_reader.py":
        return "orders_reader.py"
    return Path(source_rel).name


def build_reader_bundle(repo_root: str = ".") -> dict:
    """Reader-Bundle (orders_reader.py + flat contracts) -> orders-reader.zip."""
    repo = Path(repo_root)
    return build_bundle(repo, READER_FILES, _reader_arcname,
                        str(repo / "lambda" / "dist" / "orders-reader.zip"))


def build_health_writer_bundle(repo_root: str = ".") -> dict:
    """Health writer Lambda -> lambda/dist/health-writer.zip."""
    repo = Path(repo_root)
    return build_bundle(
        repo,
        ["agents/health/writer.py"],
        lambda _source: "handler.py",
        str(repo / "lambda" / "dist" / "health-writer.zip"),
    )


def build_health_publisher_bundle(repo_root: str = ".") -> dict:
    """Health publisher and its local contract module -> health-publisher.zip."""
    repo = Path(repo_root)
    files = [
        "agents/__init__.py",
        "agents/health/contract.py",
        "agents/health/publisher.py",
    ]
    return build_bundle(
        repo,
        files,
        lambda source: source,
        str(repo / "lambda" / "dist" / "health-publisher.zip"),
    )


if __name__ == '__main__':
    main()

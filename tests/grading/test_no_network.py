"""Grading scripts and hooks must stay offline."""

import ast
from pathlib import Path


def test_no_network_imports():
    root = Path(__file__).resolve().parents[2]
    forbidden = {
        "urllib", "http", "socket", "requests", "httpx", "aiohttp",
        "smtplib", "ftplib", "ssl", "xmlrpc", "webbrowser",
    }
    violations = []
    for directory in ("scripts", "hooks"):
        for path in sorted((root / directory).rglob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    modules = [alias.name for alias in node.names]
                elif isinstance(node, ast.ImportFrom) and node.module:
                    modules = [node.module]
                else:
                    continue
                for module in modules:
                    if module.split(".")[0] in forbidden:
                        violations.append(f"{path.relative_to(root)}:{node.lineno}: {module}")
    assert not violations, "\n".join(violations)

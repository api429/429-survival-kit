"""Exercise the classifier offline without importing the SDK or loading credentials."""
import ast
from pathlib import Path
from types import SimpleNamespace

tree = ast.parse((Path(__file__).parent / "examples/quickstart.py").read_text())
tree.body = [n for n in tree.body if
             (isinstance(n, ast.FunctionDef) and n.name == "classify_429") or
             (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in {"QUOTA_WORDS", "OVERLOAD_WORDS"})]
scope = {"RateLimitError": Exception}
exec(compile(tree, "quickstart.py", "exec"), scope)
for text, expected in [("insufficient_quota", "QUOTA"), ("server is busy", "OVERLOAD"), ("slow down", "RATE_LIMIT")]:
    result = scope["classify_429"](SimpleNamespace(response=SimpleNamespace(text=text)))
    assert result == expected
    print(text, "->", result)

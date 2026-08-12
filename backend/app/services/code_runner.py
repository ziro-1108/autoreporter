import ast
from typing import Callable, Optional

import pandas as pd


DENIED_CALLS = {"eval", "exec", "open", "compile", "input", "__import__"}
SAFE_BUILTINS = {
    "abs": abs,
    "all": all,
    "any": any,
    "bool": bool,
    "dict": dict,
    "enumerate": enumerate,
    "float": float,
    "int": int,
    "len": len,
    "list": list,
    "max": max,
    "min": min,
    "range": range,
    "round": round,
    "set": set,
    "sorted": sorted,
    "str": str,
    "sum": sum,
    "tuple": tuple,
    "zip": zip,
}


class CodeValidationError(ValueError):
    pass


def validate_function_code(code: str, expected_name: str) -> None:
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        raise CodeValidationError(f"코드 문법 오류: {exc.msg} ({exc.lineno}행)") from exc

    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef)]
    if not any(node.name == expected_name for node in functions):
        raise CodeValidationError(f"'{expected_name}' 함수가 필요합니다.")
    if any(isinstance(node, (ast.Import, ast.ImportFrom, ast.ClassDef)) for node in ast.walk(tree)):
        raise CodeValidationError("import와 class 선언은 사용할 수 없습니다. pandas는 pd로 제공됩니다.")
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and node.attr.startswith("__"):
            raise CodeValidationError("이중 밑줄 속성은 사용할 수 없습니다.")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in DENIED_CALLS:
                raise CodeValidationError(f"'{node.func.id}' 호출은 사용할 수 없습니다.")


def compile_function(code: str, expected_name: str) -> Callable:
    validate_function_code(code, expected_name)
    environment = {"__builtins__": SAFE_BUILTINS, "pd": pd}
    exec(compile(code, "<registered-function>", "exec"), environment)
    return environment[expected_name]


def validate_analysis_code(transform_code: str, report_code: Optional[str]) -> None:
    compile_function(transform_code, "transform")
    if report_code and report_code.strip():
        compile_function(report_code, "report")

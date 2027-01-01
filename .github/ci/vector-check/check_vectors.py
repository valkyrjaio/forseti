#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#
"""Check that every vector file has the form that TEST_VECTORS.md defines.

Usage: python3 check_vectors.py <repository root>

The check covers the form of a file. It cannot tell whether an expected value is right.
"""

import json
import re
import sys
from collections.abc import Iterator
from pathlib import Path, PurePosixPath
from typing import Any

KEBAB_CASE = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
OPERATION = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*(\.[a-z0-9]+(-[a-z0-9]+)*)+")
LARGEST_INTEGER = 2**53 - 1
FILE_KEYS = {"operation", "returns", "cases", "compare", "adapter"}
CASE_KEYS = {"id", "input", "expect", "throws", "fails", "message"}
STEP_KEYS = {"call", "args", "on", "catches"}
OUTCOMES = ("expect", "throws", "fails")


def unique_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"the key {key!r} occurs twice in one map")
        result[key] = value
    return result


def reject_constant(name: str) -> None:
    raise ValueError(f"{name} is not JSON")


def values_in(value: Any) -> Iterator[Any]:
    """Give the value and every value inside it."""
    yield value
    children = value.values() if isinstance(value, dict) else value if isinstance(value, list) else ()
    for child in children:
        yield from values_in(child)


def value_errors(value: Any) -> Iterator[str]:
    """Find each value that a port cannot hold."""
    for item in values_in(value):
        if isinstance(item, int) and abs(item) > LARGEST_INTEGER:
            yield f"the integer {item} is outside the range that every port can hold"
        if isinstance(item, dict) and item and list(item) == [str(index) for index in range(len(item))]:
            yield "a map has exactly the keys of a list, so PHP reads it as a list"


def fixture_errors(value: Any, fixtures: Path) -> Iterator[str]:
    for item in values_in(value):
        if not isinstance(item, dict) or "fixture" not in item:
            continue
        name = item["fixture"]
        if not isinstance(name, str):
            yield "a fixture is not a string"
        elif PurePosixPath(name).is_absolute() or ".." in PurePosixPath(name).parts:
            yield f"the fixture {name!r} is outside the fixtures directory"
        elif not (fixtures / name).is_file():
            yield f"the fixture {name!r} does not exist"


def nested_steps(value: Any) -> Iterator[tuple[str, Any]]:
    """Give the steps that a factory or a publisher runs, with the key that holds them."""
    for item in values_in(value):
        if not isinstance(item, dict):
            continue
        if "runs" in item:
            yield "runs", item["runs"]
        for key in ("publishers", "callbacks"):
            if isinstance(item.get(key), dict):
                yield from ((key, steps) for steps in item[key].values() if steps is not None)


def step_errors(steps: Any, key: str) -> Iterator[str]:
    if not isinstance(steps, list):
        yield f"{key} is not a list"
        return
    for index, step in enumerate(steps):
        if not isinstance(step, dict) or not isinstance(step.get("call"), str):
            yield f"step {index} of {key} has no call"
            continue
        if unknown := sorted(set(step) - STEP_KEYS):
            yield f"step {index} of {key} has unknown keys: {', '.join(unknown)}"
        if not isinstance(step.get("args", []), list):
            yield f"args of step {index} of {key} is not a list"
        if not isinstance(step.get("on", ""), str):
            yield f"on of step {index} of {key} is not a string"
        if step.get("catches", True) is not True:
            yield f"catches of step {index} of {key} is not true"


def expect_errors(case: dict[str, Any], returns: Any, subset: bool) -> Iterator[str]:
    """Compare the shape of expect with the shape that returns states."""
    expect = case["expect"]
    steps = case["input"].get("steps") if isinstance(case.get("input"), dict) else None

    if isinstance(returns, dict):
        if expect is None:
            return
        if not isinstance(expect, dict):
            yield "returns is a map of fields, and expect is not a map"
            return
        if unknown := sorted(set(expect) - set(returns)):
            yield f"expect has fields that returns does not state: {', '.join(unknown)}"
        missing = sorted(set(returns) - set(expect))
        if missing and not subset:
            yield f"expect has no {', '.join(missing)}, and the file does not compare a subset"
    elif isinstance(steps, list) and not isinstance(expect, (list, dict)):
        yield "the input has steps, and expect is not a list of results or a map"
    elif isinstance(steps, list) and isinstance(expect, list) and len(steps) != len(expect):
        yield f"expect has {len(expect)} results for {len(steps)} steps"


def case_errors(case: dict[str, Any], returns: Any, subset: bool, fixtures: Path) -> Iterator[str]:
    if unknown := sorted(set(case) - CASE_KEYS):
        yield f"unknown keys: {', '.join(unknown)}"

    outcomes = [key for key in OUTCOMES if key in case]
    if len(outcomes) != 1:
        yield f"a case has exactly one of expect, throws and fails, and this one has {len(outcomes)}"
    if "throws" in case and not isinstance(case["throws"], str):
        yield "throws is not a string"
    if "fails" in case and case["fails"] is not True:
        yield "fails is not true"
    if "message" in case and not isinstance(case["message"], str):
        yield "message is not a string"
    if "message" in case and "throws" not in case:
        yield "message has no throws beside it"
    if "expect" in case:
        yield from expect_errors(case, returns, subset)

    if isinstance(case.get("input"), dict) and "steps" in case["input"]:
        yield from step_errors(case["input"]["steps"], "steps")
    for key, steps in nested_steps(case.get("input")):
        yield from step_errors(steps, key)
    yield from fixture_errors(case, fixtures)
    yield from value_errors(case)


def header_errors(data: dict[str, Any], operation: str) -> Iterator[str]:
    """Check every key of a file except the cases."""
    if unknown := sorted(set(data) - FILE_KEYS):
        yield f"unknown keys: {', '.join(unknown)}"
    if data.get("operation") != operation:
        yield f"operation is {data.get('operation')!r}, and the file name says {operation!r}"
    if not OPERATION.fullmatch(operation):
        yield f"the operation {operation!r} is not in kebab case"
    if not isinstance(data.get("returns"), (str, dict)):
        yield "returns is not a type or a map of fields"
    if "compare" in data and data["compare"] != "subset":
        yield "compare is not 'subset'"
    adapter = data.get("adapter", "none")
    if not isinstance(adapter, str) or not KEBAB_CASE.fullmatch(adapter):
        yield "adapter is not a name in kebab case"


def cases_errors(data: dict[str, Any], fixtures: Path) -> Iterator[str]:
    cases = data.get("cases")
    if not isinstance(cases, list) or not cases:
        yield "cases is not a list with at least one case"
        return

    seen: set[str] = set()
    for index, case in enumerate(cases):
        if not isinstance(case, dict):
            yield f"case {index}: the case is not a map"
            continue
        name = case.get("id")
        if not isinstance(name, str) or not KEBAB_CASE.fullmatch(name):
            yield f"case {index}: the id is not in kebab case"
            name = str(index)
        elif name in seen:
            yield f"case {name}: the id occurs twice in the file"
        seen.add(name)
        for message in case_errors(case, data.get("returns"), data.get("compare") == "subset", fixtures):
            yield f"case {name}: {message}"


def file_errors(path: Path) -> Iterator[str]:
    if path.suffix != ".json" or not path.is_file():
        yield "vectors holds only .json files"
        return

    try:
        data = json.loads(
            path.read_text(encoding="utf-8"),
            object_pairs_hook=unique_keys,
            parse_constant=reject_constant,
        )
    except ValueError as error:
        yield f"the file is not valid JSON: {error}"
        return

    if not isinstance(data, dict):
        yield "the file is not a map"
        return

    component = path.parent.parent
    yield from header_errors(data, f"{component.name}.{path.stem}")
    yield from cases_errors(data, component / "fixtures")


def main(root: Path) -> int:
    # Finder writes .DS_Store into a directory, and Git ignores it.
    files = sorted(path for path in root.glob("component/*/vectors/*") if path.name != ".DS_Store")
    failures = 0
    for path in files:
        for message in file_errors(path):
            print(f"{path.relative_to(root)}: {message}")
            failures += 1
    print(f"{len(files)} vector files, {failures} errors")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))

#
# This file is part of the Valkyrja Forseti package.
#
# Copyright (c) 2016-present Melech Mizrachi
#
# Released under the MIT License. See LICENSE.md for details.
#

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from typing import Any

import check_vectors

FIELDS = {"name": "string", "size": "int"}


class CheckVectorsTest(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.vectors = self.root / "component/sample/vectors"
        self.vectors.mkdir(parents=True)
        fixtures = self.root / "component/sample/fixtures/letters"
        fixtures.mkdir(parents=True)
        (fixtures / "greeting.txt").write_text("hello\n")

    def check(self, text: str, name: str = "greeter.greet.json") -> tuple[int, list[str]]:
        (self.vectors / name).write_text(text)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            status = check_vectors.main(self.root)
        return status, output.getvalue().splitlines()

    def assert_valid(self, text: str) -> None:
        self.assertEqual((0, ["1 vector files, 0 errors"]), self.check(text))

    def assert_error(self, message: str, text: str, name: str = "greeter.greet.json") -> None:
        status, lines = self.check(text, name)
        self.assertEqual(1, status)
        self.assertEqual([f"component/sample/vectors/{name}: {message}", "1 vector files, 1 errors"], lines)

    @staticmethod
    def file(case: Any = None, **keys: Any) -> str:
        case = {"id": "a-case", "expect": "hello"} if case is None else case
        data = {"operation": "sample.greeter.greet", "returns": "string", "cases": [case]} | keys
        return json.dumps(data)

    def test_a_repository_with_no_vectors_passes(self) -> None:
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(0, check_vectors.main(self.root))
        self.assertEqual("0 vector files, 0 errors\n", output.getvalue())

    def test_valid_files_pass(self) -> None:
        steps = [{"call": "write", "args": ["a"], "on": "child", "catches": True}, {"call": "read"}]
        files = {
            "a result": self.file(),
            "an adapter": self.file(adapter="array-list"),
            "an outcome": self.file({"id": "a-case", "fails": True}),
            "a throwable with a message": self.file({"id": "a-case", "throws": "E", "message": "No."}),
            "every field": self.file({"id": "a-case", "expect": {"name": "a", "size": 1}}, returns=FIELDS),
            "a subset": self.file({"id": "a-case", "expect": {"size": 1}}, returns=FIELDS, compare="subset"),
            "no result for a map": self.file({"id": "a-case", "expect": None}, returns=FIELDS),
            "a fixture": self.file({"id": "a-case", "input": {"fixture": "letters/greeting.txt"}, "expect": 1}),
            "a fixture beside other keys": self.file(
                {"id": "a-case", "input": [{"path": "a.txt", "fixture": "letters/greeting.txt"}], "expect": 1}
            ),
            "one result for each step": self.file({"id": "a-case", "input": {"steps": steps}, "expect": [1, 2]}),
            "the state after the steps": self.file(
                {"id": "a-case", "input": {"steps": steps}, "expect": {"name": "a", "size": 1}}, returns=FIELDS
            ),
            "the state of a new object": self.file(
                {"id": "a-case", "input": {"steps": []}, "expect": {"name": "", "size": 0}}, returns=FIELDS
            ),
            "steps inside a step": self.file(
                {
                    "id": "a-case",
                    "input": {
                        "steps": [
                            {"call": "bind", "args": ["a", {"runs": [{"call": "get", "args": ["b"]}]}]},
                            {"call": "register", "args": [{"publishers": {"a": [{"call": "get"}], "b": None}}]},
                        ]
                    },
                    "expect": [None, None],
                }
            ),
            "callbacks that are no steps": self.file({"id": "a-case", "input": {"callbacks": 2}, "expect": 1}),
            "the largest integers": self.file({"id": "a-case", "input": -(2**53 - 1), "expect": 2**53 - 1}),
            "a map with the keys of no list": self.file({"id": "a-case", "input": {"1": "a"}, "expect": {}}),
        }
        for name, text in files.items():
            with self.subTest(name):
                self.assert_valid(text)

    def test_a_broken_file_fails(self) -> None:
        header: dict[str, Any] = {"operation": "sample.greeter.greet", "returns": "string"}
        files = {
            "the file is not a map": "[]",
            "the file is not valid JSON: Expecting value: line 1 column 1 (char 0)": "hello",
            "the file is not valid JSON: NaN is not JSON": '{"operation": NaN}',
            "the file is not valid JSON: the key 'id' occurs twice in one map": '{"id": 1, "id": 2}',
            "unknown keys: compair": self.file(compair="subset"),
            "operation is 'sample.other', and the file name says 'sample.greeter.greet'": self.file(
                operation="sample.other"
            ),
            "returns is not a type or a map of fields": self.file(returns=1),
            "compare is not 'subset'": self.file(compare="all"),
            "adapter is not a name in kebab case": self.file(adapter="S3"),
            "cases is not a list with at least one case": json.dumps(header | {"cases": []}),
            "case 0: the case is not a map": self.file("a-case"),
            "case 0: the id is not in kebab case": self.file({"id": "A case", "expect": 1}),
            "case a-case: the id occurs twice in the file": json.dumps(
                header | {"cases": [{"id": "a-case", "expect": 1}, {"id": "a-case", "expect": 2}]}
            ),
        }
        for message, text in files.items():
            with self.subTest(message):
                self.assert_error(message, text)

    def test_a_file_with_no_returns_fails(self) -> None:
        self.assert_error(
            "returns is not a type or a map of fields",
            json.dumps({"operation": "sample.greeter.greet", "cases": [{"id": "a-case", "expect": 1}]}),
        )

    def test_a_name_outside_kebab_case_fails(self) -> None:
        for name in ("A-case", "a-case X", "a--case", "-a", "", 1):
            with self.subTest(name):
                self.assert_error("case 0: the id is not in kebab case", self.file({"id": name, "expect": 1}))
                self.assert_error("adapter is not a name in kebab case", self.file(adapter=name))

    def test_a_file_name_outside_kebab_case_fails(self) -> None:
        for name in ("Greeter.greet", "greeter.greet X", "greeter..greet"):
            with self.subTest(name):
                operation = f"sample.{name}"
                message = f"the operation {operation!r} is not in kebab case"
                self.assert_error(message, self.file(operation=operation), f"{name}.json")
                (self.vectors / f"{name}.json").unlink()

    def test_a_file_of_another_type_fails(self) -> None:
        self.assert_error("vectors holds only .json files", "hello", "notes.txt")

    def test_a_directory_fails(self) -> None:
        (self.vectors / "nested.json").mkdir()
        status, lines = self.check(self.file())
        self.assertEqual(1, status)
        self.assertEqual("component/sample/vectors/nested.json: vectors holds only .json files", lines[0])

    def test_a_broken_case_fails(self) -> None:
        def steps(value: Any, expect: Any = None) -> dict[str, Any]:
            return {"input": {"steps": value}, "expect": [None] * len(value) if expect is None else expect}

        cases: dict[str, dict[str, Any]] = {
            "unknown keys: throw": {"expect": 1, "throw": "E"},
            "a case has exactly one of expect, throws and fails, and this one has 0": {},
            "a case has exactly one of expect, throws and fails, and this one has 2": {"expect": 1, "fails": True},
            "throws is not a string": {"throws": True},
            "fails is not true": {"fails": False},
            "message is not a string": {"throws": "E", "message": 1},
            "message has no throws beside it": {"fails": True, "message": "No."},
            "a fixture is not a string": {"input": {"fixture": 1}, "expect": 1},
            "the fixture 'letters' does not exist": {"input": [{"fixture": "letters"}], "expect": 1},
            "the fixture 'letters/gone.txt' does not exist": {
                "input": [{"path": "a.txt", "fixture": "letters/gone.txt"}],
                "expect": 1,
            },
            "the fixture '../vectors/greeter.greet.json' is outside the fixtures directory": {
                "input": {"fixture": "../vectors/greeter.greet.json"},
                "expect": 1,
            },
            "the fixture '/etc/hosts' is outside the fixtures directory": {
                "input": {"fixture": "/etc/hosts"},
                "expect": 1,
            },
            "the integer 9007199254740992 is outside the range that every port can hold": {"expect": 2**53},
            "the integer -9007199254740992 is outside the range that every port can hold": {
                "input": [-(2**53)],
                "expect": 1,
            },
            "a map has exactly the keys of a list, so PHP reads it as a list": {"expect": {"0": "a", "1": "b"}},
            "steps is not a list": steps({}),
            "step 0 of steps has no call": steps([{"args": []}]),
            "step 1 of steps has no call": steps([{"call": "read"}, "read"]),
            "step 0 of steps has unknown keys: arg": steps([{"call": "read", "arg": []}]),
            "args of step 0 of steps is not a list": steps([{"call": "read", "args": "a"}]),
            "on of step 0 of steps is not a string": steps([{"call": "read", "on": 1}]),
            "catches of step 0 of steps is not true": steps([{"call": "read", "catches": False}]),
            "runs is not a list": steps([{"call": "bind", "args": [{"runs": "get"}]}]),
            "step 0 of runs has no call": steps([{"call": "bind", "args": [{"runs": [{"cal": "get"}]}]}]),
            "step 0 of publishers has no call": steps(
                [{"call": "register", "args": [{"publishers": {"a": [{"cal": "get"}]}}]}]
            ),
            "step 0 of callbacks has no call": {"input": {"callbacks": {"a": [{"cal": "get"}]}}, "expect": 1},
            "the input has steps, and expect is not a list of results or a map": steps([{"call": "read"}], 5),
            "expect has 1 results for 2 steps": steps([{"call": "read"}, {"call": "read"}], [1]),
            "expect has 2 results for 1 steps": steps([{"call": "read"}], [1, 2]),
        }
        for message, case in cases.items():
            with self.subTest(message):
                self.assert_error(f"case a-case: {message}", self.file({"id": "a-case"} | case))

    def test_a_map_with_the_keys_of_a_list_fails_in_the_input(self) -> None:
        self.assert_error(
            "case a-case: a map has exactly the keys of a list, so PHP reads it as a list",
            self.file({"id": "a-case", "input": {"0": "a"}, "expect": 1}),
        )

    def test_the_state_after_the_steps_has_every_field(self) -> None:
        self.assert_error(
            "case a-case: expect has no size, and the file does not compare a subset",
            self.file({"id": "a-case", "input": {"steps": []}, "expect": {"name": "a"}}, returns=FIELDS),
        )

    def test_an_empty_result_fails(self) -> None:
        self.assert_error(
            "case a-case: returns is a map of fields, and expect is not a map",
            self.file({"id": "a-case", "expect": []}, returns=FIELDS),
        )
        self.assert_error(
            "case a-case: expect has no name, size, and the file does not compare a subset",
            self.file({"id": "a-case", "expect": {}}, returns=FIELDS),
        )

    def test_a_file_that_finder_writes_is_no_vector(self) -> None:
        (self.vectors / ".DS_Store").write_text("")
        self.assert_valid(self.file())

    def test_a_result_that_differs_from_returns_fails(self) -> None:
        cases = {
            "returns is a map of fields, and expect is not a map": "a",
            "expect has fields that returns does not state: color": {"name": "a", "size": 1, "color": "red"},
            "expect has no size, and the file does not compare a subset": {"name": "a"},
        }
        for message, expect in cases.items():
            with self.subTest(message):
                text = self.file({"id": "a-case", "expect": expect}, returns=FIELDS)
                self.assert_error(f"case a-case: {message}", text)


if __name__ == "__main__":
    unittest.main()

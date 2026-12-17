import pytest

pytestmark = pytest.mark.differential


def semantic(result):
    return [
        [item["__id__"], item["name"], item["result"], bool(item["changes"])]
        for item in sorted(result.values(), key=lambda item: item["__run_num__"])
    ]


@pytest.mark.parametrize(
    ("level", "function"),
    [("high", "state.show_sls"), ("low", "state.show_low_sls")],
    ids=["high", "low"],
)
def test_compilation(call, compare, level, function):
    result = call("one", function, "example")["one"]
    ids = set(result) if level == "high" else {chunk["__id__"] for chunk in result}
    assert ids == {"installed", "copy"}, result
    compare({level: result})


def test_highstate_dry_run_apply_and_converge(root, call, compare):
    target = root / "output"
    observations = {}
    applied = False
    for dry in (True, False, False):
        result = call("one", "state.highstate", test=dry)["one"]
        assert len(result) == 2, result
        pkg, copy = sorted(result.values(), key=lambda item: item["__run_num__"])
        assert pkg["name"] == "base-files" and pkg["result"] is True
        assert copy["name"] == str(target)
        if dry:
            assert copy["result"] is None and not target.exists()
        else:
            assert copy["result"] is True and target.read_text().strip() == "synthetic"
            assert bool(copy["changes"]) == (not applied)
        observations.setdefault("apply", []).append(semantic(result))
        applied = not dry
    compare(observations)


def test_requisite_blocks_dependent_file(root, call, compare):
    result = call("one", "state.sls", "failure")["one"]
    assert len(result) == 2 and all(item["result"] is False for item in result.values())
    assert "requisite" in str(result).lower() and not (root / "forbidden").exists()
    compare({"failure": semantic(result)})

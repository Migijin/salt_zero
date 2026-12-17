import pytest

import salt.config
import salt.loader

pytestmark = pytest.mark.differential


@pytest.fixture(scope="module")
def transitions(tmp_path_factory):
    """Record the real service state lifecycle against an in-memory init backend."""
    root = tmp_path_factory.mktemp("init")
    steps = {}
    opts = salt.config.minion_config(str(root / "unused-config"))
    opts.update(root_dir=str(root), cachedir=str(root), grains={"os": "Debian"})
    status = {"running": False, "enabled": False}
    events = []

    def transition(key, value):
        def apply(name):
            assert name == "fixture"
            events.append([key, value])
            status[key] = value
            return True

        return apply

    functions = {
        "service.available": lambda name: name == "fixture",
        "service.status": lambda name, sig=None: status["running"],
        "service.enabled": lambda name: status["enabled"],
        "service.disabled": lambda name: not status["enabled"],
        "service.start": transition("running", True),
        "service.stop": transition("running", False),
        "service.enable": transition("enabled", True),
        "service.disable": transition("enabled", False),
    }
    for action, desired in (("running", True), ("dead", False)):
        for phase in ("preview", "apply", "repeat"):
            dry = phase == "preview"
            states = salt.loader.states(
                dict(opts, test=dry),
                functions,
                {},
                {},
                loaded_base_name=f"contract.{action}.{phase}",
            )
            before = len(events)
            ret = states["service." + action]("fixture", enable=desired)
            steps[action, phase] = ret, len(events) - before, status.copy()
    return steps, events


@pytest.mark.parametrize("action", ["running", "dead"])
@pytest.mark.parametrize("phase", ["preview", "apply", "repeat"])
def test_service_lifecycle(action, phase, transitions, compare):
    steps, _ = transitions
    ret, calls, status = steps[action, phase]
    dry = phase == "preview"
    desired = action == "running"
    assert ret["result"] is (None if dry else True), ret
    assert calls == (2 if phase == "apply" else 0), ret
    assert set(status.values()) == {not desired if dry else desired}
    compare({f"{action} {phase}": [ret["result"], ret["changes"]]})


def test_service_effect_order(transitions, compare):
    _, events = transitions
    compare({"service effects": events})

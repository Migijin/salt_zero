import pytest


@pytest.fixture(scope="module")
def transitions(tmp_path_factory):
    root = tmp_path_factory.mktemp("init")
    observations = {}
    """Exercise stock service states without an init system or a host bus."""
    import salt.config
    import salt.loader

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
            assert ret["result"] is (None if dry else True), ret
            assert len(events) - before == (2 if phase == "apply" else 0), (events, ret)
            assert set(status.values()) == {not desired if dry else desired}
            observations[f"{action} {phase}"] = [ret["result"], ret["changes"]]
    observations["service effects"] = events
    return observations


@pytest.mark.differential
@pytest.mark.parametrize(
    "step",
    [
        "running preview",
        "running apply",
        "running repeat",
        "dead preview",
        "dead apply",
        "dead repeat",
        "service effects",
    ],
)
def test_service_lifecycle(step, transitions, compare):
    compare({step: transitions[step]})

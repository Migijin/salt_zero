from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import salt.config
import salt.fileserver.roots as roots


def test_simultaneous_first_list(tmp_path, monkeypatch):
    source = tmp_path / "states"
    source.mkdir()
    (source / "module.py").write_text("def probe(): return True\n")
    opts = dict(
        salt.config.DEFAULT_MASTER_OPTS,
        cachedir=str(tmp_path),
        file_roots={"base": [str(source)]},
    )
    monkeypatch.setattr(roots, "__opts__", opts, raising=False)
    directory = tmp_path / "file_lists" / "roots"
    both_ready = Barrier(2, timeout=10)
    makedirs = roots.os.makedirs

    def simultaneous(path, *args, **kwargs):
        if path == str(directory):
            both_ready.wait()
        return makedirs(path, *args, **kwargs)

    monkeypatch.setattr(roots.os, "makedirs", simultaneous)
    with ThreadPoolExecutor(2) as workers:
        results = list(
            workers.map(roots.file_list, [{"saltenv": "base"} for _ in range(2)])
        )
    assert results == [["module.py"], ["module.py"]]


def test_non_directory_cache_path_is_reported(tmp_path, monkeypatch, caplog):
    (tmp_path / "file_lists").write_text("occupied")
    monkeypatch.setattr(
        roots,
        "__opts__",
        {"cachedir": str(tmp_path), "file_roots": {"base": []}},
        raising=False,
    )
    assert roots.file_list({"saltenv": "base"}) == []
    assert "Unable to make cachedir" in caplog.text
    assert (tmp_path / "file_lists").read_text() == "occupied"

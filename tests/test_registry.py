from pathlib import Path
from uni_builder.adapters.registry import AdapterRegistry


class FakeAdapter:
    name = "fake"

    def detect(self, root):
        return True


def test_registry_registration():
    registry = AdapterRegistry()
    adapter = FakeAdapter()

    registry.register(adapter)

    assert registry.available() == ["fake"]


def test_registry_selection(tmp_path):
    registry = AdapterRegistry()
    adapter = FakeAdapter()
    registry.register(adapter)

    assert registry.get_adapter(tmp_path) is adapter


def test_registry_unknown_project(tmp_path):
    registry = AdapterRegistry()

    try:
        registry.get_adapter(tmp_path)
        assert False, "Expected RuntimeError"
    except RuntimeError:
        pass

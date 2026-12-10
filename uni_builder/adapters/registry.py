from pathlib import Path
from importlib import import_module


class AdapterRegistry:
    def __init__(self):
        self._adapters = []

    def register(self, adapter):
        if not any(a.name == adapter.name for a in self._adapters):
            self._adapters.append(adapter)

    def get_adapter(self, root: Path):
        matches = [a for a in self._adapters if a.detect(root)]

        if not matches:
            raise RuntimeError("No supported Android build technology detected.")

        if len(matches) > 1:
            matches.sort(key=lambda a: getattr(a, "priority", 100))
        
        return matches[0]

    def available(self):
        return [a.name for a in self._adapters]


def create_default_registry():
    registry = AdapterRegistry()

    adapters = [
        ("uni_builder.adapters.flutter", "FlutterAdapter"),
        ("uni_builder.adapters.react_native", "ReactNativeAdapter"),
        ("uni_builder.adapters.web_wrapper", "WebWrapperAdapter"),
        ("uni_builder.adapters.gradle", "GradleAdapter"),
    ]

    for module_name, class_name in adapters:
        try:
            module = import_module(module_name)
            adapter_class = getattr(module, class_name)
            registry.register(adapter_class())
        except (ImportError, AttributeError) as exc:
            print(f"Adapter unavailable: {class_name}: {exc}")

    return registry

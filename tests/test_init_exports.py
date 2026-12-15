import importlib


def test_init_has_version() -> None:
    if 'openapilint':
        mod = importlib.import_module('openapilint')
        assert hasattr(mod, '__version__')

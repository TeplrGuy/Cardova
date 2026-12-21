import inspect
from app import config_loader


def test_yaml_loader_uses_safe_loader():
    source = inspect.getsource(config_loader.load_config)
    assert "safe_load" in source
    assert "yaml.load(" not in source


def test_pyyaml_is_patched():
    requirements = open("requirements.txt", encoding="utf-8").read()
    assert "PyYAML==5.4.1" not in requirements

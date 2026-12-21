import yaml


def load_config(path):
    with open(path, "r", encoding="utf-8") as stream:
        return yaml.load(stream)

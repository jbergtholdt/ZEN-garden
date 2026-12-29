import pytest

from zen_garden import ModelSchema
from zen_garden.config import Config


@pytest.mark.parametrize("retrofitting", [[], ["ccs"], ["ccs", "hydrogen_ready"]])
def test_each_technology_is_listed_once(tmp_path, retrofitting):
    """Several retrofitting technologies must not be added more than once."""
    technologies = {
        "set_conversion_technologies": ["boiler"],
        "set_retrofitting_technologies": retrofitting,
        "set_transport_technologies": ["pipeline"],
        "set_storage_technologies": ["storage"],
    }
    technology_path = tmp_path / "set_technologies"
    folders = {
        "set_conversion_technologies": technology_path / "set_conversion_technologies",
        "set_retrofitting_technologies": technology_path
        / "set_conversion_technologies"
        / "set_retrofitting_technologies",
        "set_transport_technologies": technology_path / "set_transport_technologies",
        "set_storage_technologies": technology_path / "set_storage_technologies",
    }
    (tmp_path / "set_carriers").mkdir()
    config = Config()
    config.analysis.dataset = str(tmp_path)
    for set_name, names in technologies.items():
        config.system[set_name] = list(names)
        folders[set_name].mkdir(parents=True, exist_ok=True)
        for name in names:
            (folders[set_name] / name).mkdir()
            (folders[set_name] / name / "attributes.yaml").touch()

    system = ModelSchema(config).create_for_scenario({}).config.system

    conversion = ["boiler", *retrofitting]
    assert system.set_conversion_technologies == conversion
    assert system.set_retrofitting_technologies == retrofitting
    assert system.set_technologies == [*conversion, "pipeline", "storage"]

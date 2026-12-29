"""Tests for creating the model schema of a scenario."""

from pathlib import Path

import pytest

from zen_garden import ModelSchema
from zen_garden.config import Config
from zen_garden.model.component.parameter.parameter import InputParameter

FIXTURES = Path(__file__).parents[1] / "end_to_end" / "fixtures"


class PluginParameter(InputParameter):
    """Parameter that a plugin adds."""

    name = "plugin_parameter"
    doc = "Parameter of a plugin"
    symbol = "p"
    indices = ()
    unit_category = {}


@pytest.fixture
def schema() -> ModelSchema:
    """Return the schema of a dataset with two carriers and three technologies."""
    config = Config.from_file(
        FIXTURES / "config.yaml", dataset_path=FIXTURES / "test_4b"
    )
    return ModelSchema(config)


def test_settings_of_the_scenario_are_applied_to_a_copy(schema):
    before = schema.config.model_dump()

    first = schema.create_for_scenario(
        {
            "system": {"reference_year": 2030, "set_transport_technologies": []},
            "analysis": {"objective": "total_carbon_emissions"},
            "solver": {"use_scaling": not schema.config.solver.use_scaling},
        }
    )
    second = schema.create_for_scenario({})

    assert first.config.system.reference_year == 2030
    assert first.config.analysis.objective == "total_carbon_emissions"
    assert first.config.solver.use_scaling is not schema.config.solver.use_scaling
    assert "natural_gas_pipeline" not in first.config.system.set_technologies
    # neither the original schema nor the next scenario is affected
    assert schema.config.model_dump() == before
    assert second.config.system.reference_year == before["system"]["reference_year"]
    assert "natural_gas_pipeline" in second.config.system.set_technologies


def test_all_technologies_are_listed(schema):
    system = schema.create_for_scenario({}).config.system

    assert system.set_technologies == [
        *system.set_conversion_technologies,
        *system.set_transport_technologies,
        *system.set_storage_technologies,
    ]


def test_a_change_to_a_set_applies_to_its_elements_except_the_excluded(schema):
    scenario = schema.create_for_scenario(
        {
            "set_carriers": {"price_import": {"default_op": 2, "exclude": ["heat"]}},
            "set_technologies": {"lifetime": {"default_op": 3}},
        }
    ).scenario_dict

    assert scenario.get_default("natural_gas", "price_import") == ("attributes", 2)
    assert scenario.get_default("heat", "price_import") == ("attributes", 1)
    for technology in ("natural_gas_boiler", "natural_gas_pipeline"):
        assert scenario.get_default(technology, "lifetime") == ("attributes", 3)


def test_an_unknown_setting_raises(schema):
    with pytest.raises(AssertionError, match="does not have this key"):
        schema.create_for_scenario({"system": {"not_a_setting": 1}})


def test_a_technology_without_input_data_raises(schema):
    with pytest.raises(FileNotFoundError, match="not_a_technology"):
        schema.create_for_scenario(
            {"system": {"set_storage_technologies": ["not_a_technology"]}}
        )


def test_components_of_plugins_are_kept(schema):
    schema.add_parameter(PluginParameter)

    scenario = schema.create_for_scenario({})

    assert PluginParameter in scenario.parameters
    assert scenario.parameters == schema.parameters

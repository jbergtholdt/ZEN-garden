"""Test for the configuration that is saved with the results."""

import json
import shutil
from pathlib import Path

from zen_garden import run

FIXTURES = Path(__file__).parents[2] / "end_to_end" / "fixtures"


def test_only_the_saved_paths_are_relative(tmp_path):
    """Later steps and scenarios still need the absolute paths."""
    dataset = tmp_path / "dataset"
    shutil.copytree(FIXTURES / "test_1a", dataset)
    output = tmp_path / "out"

    config = run(
        config=FIXTURES / "config.yaml", dataset=dataset, folder_output=output
    ).config

    assert config.analysis.dataset == str(dataset)
    assert config.analysis.folder_output == str(output)
    assert config.solver.solver_dir == str(output)
    analysis = json.loads((output / "dataset" / "analysis.json").read_text())
    solver = json.loads((output / "dataset" / "solver.json").read_text())
    for saved, path in (
        (analysis["dataset"], dataset),
        (analysis["folder_output"], output),
        (solver["solver_dir"], output),
    ):
        assert not Path(saved).is_absolute()
        assert Path(saved).resolve() == path.resolve()

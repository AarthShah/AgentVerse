import os
import tempfile
import pytest
from agentverse.cli import create_project


def test_create_project_success():
    with tempfile.TemporaryDirectory() as tmpdir:
        project_name = "test_project"
        project_path = os.path.join(tmpdir, project_name)
        requirements = "Build a simple web app."

        create_project(project_name=project_name, requirements=requirements, base_dir=tmpdir)

        assert os.path.isdir(project_path)
        readme_path = os.path.join(project_path, "README.md")
        assert os.path.isfile(readme_path)

        with open(readme_path, "r", encoding="utf-8") as f:
            content = f.read()

        assert project_name in content
        assert requirements in content


def test_create_project_already_exists():
    with tempfile.TemporaryDirectory() as tmpdir:
        project_name = "existing_project"
        project_path = os.path.join(tmpdir, project_name)
        os.makedirs(project_path)

        with pytest.raises(FileExistsError):
            create_project(project_name=project_name, requirements="Some requirements", base_dir=tmpdir)

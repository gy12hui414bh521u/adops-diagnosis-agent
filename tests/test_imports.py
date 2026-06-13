"""Smoke test: verify that all adops_agent subpackages can be imported."""


def test_import_adops_agent():
    """Top-level package must be importable."""
    import adops_agent
    assert adops_agent.__version__ == "0.1.0"


def test_import_data():
    """data subpackage must be importable."""
    from adops_agent import data
    assert data is not None


def test_import_tools():
    """tools subpackage must be importable."""
    from adops_agent import tools
    assert tools is not None


def test_import_evidence():
    """evidence subpackage must be importable."""
    from adops_agent import evidence
    assert evidence is not None


def test_import_control():
    """control subpackage must be importable."""
    from adops_agent import control
    assert control is not None


def test_import_runbooks():
    """runbooks subpackage must be importable."""
    from adops_agent import runbooks
    assert runbooks is not None


def test_import_agent():
    """agent subpackage must be importable."""
    from adops_agent import agent
    assert agent is not None


def test_import_evaluation():
    """evaluation subpackage must be importable."""
    from adops_agent import evaluation
    assert evaluation is not None

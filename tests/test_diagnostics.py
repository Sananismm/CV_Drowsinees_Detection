from app.services.diagnostics import snapshot


def test_diagnostics_reports_unavailable_hardware_honestly():
    result = snapshot()
    assert 'Unavailable' in result['gpio']
    assert isinstance(result['temperatures_c'], dict)
    assert 'platform' in result

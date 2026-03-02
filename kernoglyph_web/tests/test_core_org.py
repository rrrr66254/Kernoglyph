from kernoglyph_core.org import build_agents_snapshot


def test_fast_skips_enterprise_rooms():
    rooms = build_agents_snapshot('fast')
    assert 'Security' not in rooms
    assert 'Marketing' in rooms
    assert len(rooms['Marketing']) == 4


def test_enterprise_includes_enterprise_rooms():
    rooms = build_agents_snapshot('enterprise')
    assert 'Security' in rooms
    assert len(rooms['Security']) == 4

from pathlib import Path
from uuid import uuid4

from apps.worker.runner import run_job
from kernoglyph_core.models import BuildState
from kernoglyph_core.org import build_agents_snapshot


def test_worker_emits_meeting_events(tmp_path: Path):
    events = []
    state = BuildState(
        build_id=str(uuid4()),
        user_request='Build API',
        mode='fast',
        deploy='none',
        stack='fastapi',
        project_name='build-api',
        agents_snapshot=build_agents_snapshot('fast')
    )
    run_job(state, tmp_path / state.build_id, events.append)
    kinds = [e['event'] for e in events]
    assert 'meeting_update' in kinds
    assert 'fix_request' in kinds
    assert (tmp_path / state.build_id / 'state.json').exists()

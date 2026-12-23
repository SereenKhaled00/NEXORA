"""Platform entry points. Obtain the session only from the current request."""
from flask import current_app
from .session_manager import get_session_context
from .workspace_store import WorkspaceError


def active_workspace():
    context = get_session_context()
    if context is None:
        raise WorkspaceError('inactive_session')
    return current_app.extensions['workspace_store'], context['session_id']


def load_jobs_context():
    store, sid = active_workspace()
    binding, _ = store.read(sid)
    bundle = store.results(sid, binding).get('bundle')
    if bundle is None:
        return None
    jobs = bundle['jobs']
    return dict(resume_id=binding.resume_id, mode=binding.input_mode,
                resume_processing_version=jobs['resume_processing_version'],
                release_status=jobs['release_status'], bundle=bundle)

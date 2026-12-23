"""Session-owned profiles and derived results for a single Flask process."""
from copy import deepcopy
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from threading import RLock
from time import monotonic

from .workflow import WorkflowService


class WorkspaceError(ValueError):
    """Reason codes only. Never include profile contents."""


@dataclass(frozen=True)
class Binding:
    session_id: str
    resume_id: str
    input_mode: str
    data_snapshot: str
    profile_revision: int
    title_source: str | None

    def record(self):
        return asdict(self)


class WorkspaceStore:
    def __init__(self, sessions, retention=3600, capacity=200, clock=monotonic):
        if type(retention) is not int or retention <= 0 or type(capacity) is not int or capacity <= 0:
            raise ValueError('invalid_limits')
        self.sessions = sessions
        self.workflow = WorkflowService(sessions)
        self.retention, self.capacity, self.clock = retention, capacity, clock
        self._lock = RLock()
        self._entries = {}

    def _purge(self):
        now = self.clock()
        for key in list(self._entries):
            if self._entries[key]['deadline'] <= now:
                del self._entries[key]

    def forget(self, sid):
        with self._lock:
            self._entries.pop(sid, None)

    def _current(self, sid, expected=None):
        self._purge()
        entry = self._entries.get(sid)
        if entry is None:
            raise WorkspaceError('profile_unavailable')
        ctx = self.sessions.get(sid)
        binding = entry['binding']
        if (not ctx or ctx['processing_status'] not in ('completed', 'partial')
                or any(ctx[k] != getattr(binding, k) for k in
                       ('session_id', 'resume_id', 'input_mode', 'data_snapshot'))):
            self.forget(sid)
            raise WorkspaceError('session_unavailable')
        if expected is not None and binding != expected:
            raise WorkspaceError('stale_or_foreign_result')
        return entry

    def start(self, sid, profile, *, approved_snapshot, verified_manifest, outcome='completed'):
        """Call only for successful, trusted server exports in a fresh idle session."""
        p = deepcopy(profile)
        if (not isinstance(verified_manifest, dict) or verified_manifest.get('passed') is not True
                or verified_manifest.get('data_snapshot') != approved_snapshot
                or not isinstance(approved_snapshot, str) or not approved_snapshot.strip()):
            raise WorkspaceError('snapshot_unverified')
        if (not isinstance(p, dict) or p.get('input_mode') not in ('demo','external')
                or not isinstance(p.get('resume_id'), str) or not p['resume_id'].strip()
                or type(p.get('profile_revision')) is not int or p['profile_revision'] != 1
                or 'title_source' not in p or p['title_source'] not in (None,'header_title','latest_job')
                or outcome not in ('completed','partial')):
            raise WorkspaceError('invalid_initial_profile')
        binding = Binding(sid,p['resume_id'],p['input_mode'],approved_snapshot,1,p['title_source'])
        with self._lock:
            self._purge()
            if len(self._entries) >= self.capacity:
                raise WorkspaceError('workspace_full')
            self.workflow.begin(sid,binding.input_mode,approved_snapshot,binding.resume_id)
            ctx = self.workflow.finish(sid,outcome)
            remaining = (datetime.fromisoformat(ctx['expires_at']) - datetime.now(UTC)).total_seconds()
            limit = min(remaining,self.retention) if binding.input_mode == 'external' else remaining
            self._entries[sid] = dict(binding=binding,profile=p,deadline=self.clock()+limit,results={})
            self._current(sid,binding)
            return binding

    def read(self, sid):
        with self._lock:
            entry = self._current(sid)
            return entry['binding'], deepcopy(entry['profile'])

    def edit_title(self, sid, expected, raw, *, set_user_title, enabled):
        """Use Maymona's service. An edit never renews the original retention period."""
        if not isinstance(expected, Binding):
            raise WorkspaceError("invalid_binding")
        with self._lock:
            entry = self._current(sid,expected)
            old = entry['profile']
            if (expected.input_mode != 'external' or enabled is not True
                    or old.get('extracted_professional_title') is not None):
                raise WorkspaceError('title_not_allowed')
            p = deepcopy(old)
            error = set_user_title(p,raw,enabled)
            if error:
                raise WorkspaceError('invalid_title')
            if p.get('user_provided_title') == old.get('user_provided_title'):
                return expected
            title = p.get('user_provided_title')
            if (not isinstance(title,str) or not title.strip() or p.get('professional_title') != title
                    or p.get('title_source') != 'user_provided' or p.get('title_ready') is not True
                    or type(p.get('profile_revision')) is not int
                    or p['profile_revision'] != expected.profile_revision+1
                    or any(old.get(k) != p.get(k) for k in ('resume_id','input_mode','data_snapshot',
                        'accepted_esco_uris','skills_status','usable_for_matching','extraction_status',
                        'extracted_professional_title','employment_history','primary_occupation'))):
                raise WorkspaceError('invalid_title_transition')
            self._current(sid,expected)
            new = Binding(sid,expected.resume_id,'external',expected.data_snapshot,
                          p['profile_revision'],'user_provided')
            entry.update(binding=new,profile=p,results={})
            return new

    def publish(self, sid, binding, bundle):
        """Publish once per revision. Recheck after computation and before storing."""
        if not isinstance(binding,Binding) or not isinstance(bundle,dict):
            raise WorkspaceError('invalid_bundle')
        data = deepcopy(bundle)
        ids = set()
        for section, rows in [('jobs','direct_recommendations'),('careers','career_opportunities')]:
            part = data.get(section)
            if (not isinstance(part,dict) or part.get('resume_id') != binding.resume_id
                    or part.get('mode') != binding.input_mode or not isinstance(part.get(rows),list)):
                raise WorkspaceError('wrong_bundle')
            if section == 'jobs' and len(part[rows]) > 5:
                raise WorkspaceError('invalid_top5')
            for row in part[rows]:
                jid = row.get('job_id') if isinstance(row,dict) else None
                if (not isinstance(jid,str) or not jid.strip() or jid in ids
                        or row.get('resume_id') != binding.resume_id):
                    raise WorkspaceError('invalid_job')
                ids.add(jid)
        for field in ('resume_processing_version','release_status'):
            if not data['jobs'].get(field) or data['jobs'][field] != data['careers'].get(field):
                raise WorkspaceError('inconsistent_release')
        with self._lock:
            results = self._current(sid,binding)['results']
            if 'bundle' in results:
                raise WorkspaceError('already_published')
            results['bundle'] = data

    def results(self, sid, binding):
        if not isinstance(binding, Binding):
            raise WorkspaceError('invalid_binding')
        with self._lock:
            return deepcopy(self._current(sid,binding)['results'])

    def set_downstream(self, sid, binding, key, value):
        if not isinstance(binding, Binding) or key not in ('selected_job_id','skills','learning','traceability'):
            raise WorkspaceError('invalid_result')
        with self._lock:
            results = self._current(sid,binding)['results']
            if 'bundle' not in results:
                raise WorkspaceError('jobs_required')
            rows = results['bundle']['jobs']['direct_recommendations']
            if key == 'selected_job_id':
                if value not in [row['job_id'] for row in rows]:
                    raise WorkspaceError('invalid_selection')
                if value != results.get(key):
                    for old_key in ('skills','learning','traceability'):
                        results.pop(old_key,None)
            results[key] = deepcopy(value)

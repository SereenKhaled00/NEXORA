from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from app import create_app
from app.shared.workspace_store import WorkspaceError, WorkspaceStore
from app.shared.session_manager import ensure_session, reset_session
from app.shared.workspace_manager import load_jobs_context


def title(p, raw, enabled):
    if not raw.strip():
        return 'invalid'
    if p.get('user_provided_title') != raw.strip():
        p.update(professional_title=raw.strip(), user_provided_title=raw.strip(),
                 title_source='user_provided', title_ready=True,
                 profile_revision=p['profile_revision']+1)


class StoreTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.app = create_app(dict(SECRET_KEY='test', TESTING=True,
            SESSION_DATABASE_NAME=str(Path(tmp.name)/'sessions.db')))
        self.sessions = self.app.extensions['session_store']
        self.ws = self.app.extensions['workspace_store']
        self.sid = self.sessions.create()['session_id']
        self.p = dict(input_mode='external', resume_id='ext_example', title_source=None,
                      profile_revision=1, accepted_esco_uris=['sample'])
        self.opts = dict(approved_snapshot='test', verified_manifest=dict(passed=True,data_snapshot='test'))
        part = dict(mode='external', resume_id='ext_example',resume_processing_version='test',release_status='test')
        self.rows = [dict(job_id='direct', resume_id='ext_example',rank=1)]
        self.bundle = dict(jobs=dict(part,direct_recommendations=self.rows),
                           careers=dict(part,career_opportunities=[]))

    def start(self):
        return self.ws.start(self.sid,self.p,**self.opts)

    def change(self,b,s='Designer'):
        return self.ws.edit_title(self.sid,b,s,set_user_title=title,enabled=True)

    def test_wrong_manifest(self):
        self.opts['verified_manifest']['passed']=False
        with self.assertRaises(WorkspaceError): self.start()
        self.assertEqual(self.sessions.get(self.sid)['processing_status'],'idle')

    def test_copy(self):
        self.start()
        self.p['accepted_esco_uris'].clear()
        self.ws.read(self.sid)[1]['accepted_esco_uris'].clear()
        self.assertEqual(self.ws.read(self.sid)[1]['accepted_esco_uris'],['sample'])

    def test_revision(self):
        b=self.change(self.start())
        self.assertEqual(b.profile_revision,2)
        self.ws.publish(self.sid,b,self.bundle)
        for k in ('selected_job_id','skills','learning','traceability'):
            self.ws.set_downstream(self.sid,b,k,'direct')
        self.assertEqual(self.change(b,' Designer '),b)
        self.assertEqual(len(self.ws.results(self.sid,b)),5)
        new=self.change(b,'Accountant')
        self.assertEqual(new.profile_revision,3)
        self.assertEqual(self.ws.results(self.sid,new),{})

    def test_late_job(self):
        b=self.start()
        self.change(b)
        with self.assertRaises(WorkspaceError): self.ws.publish(self.sid,b,self.bundle)

    def test_wrong_owner(self):
        b=self.start()
        other=self.sessions.create()['session_id']
        self.ws.start(other,self.p,**self.opts)
        with self.assertRaises(WorkspaceError): self.ws.publish(other,b,self.bundle)

    def test_reset(self):
        with self.app.test_request_context('/'):
            self.sid=ensure_session()['session_id']
            b=self.change(self.start())
            self.ws.publish(self.sid,b,self.bundle)
            self.assertEqual(load_jobs_context()['bundle'],self.bundle)
            reset_session()
            self.assertNotIn(self.sid,self.ws._entries)
            with self.assertRaises(WorkspaceError): load_jobs_context()

    def test_retention(self):
        self.ws=WorkspaceStore(self.sessions,clock=lambda:0)
        b=self.start()
        self.ws.clock=lambda:3599
        self.change(b)
        self.ws.clock=lambda:3600
        with self.assertRaises(WorkspaceError): self.ws.read(self.sid)

    def test_session_removed(self):
        self.start()
        self.sessions.delete(self.sid)
        with self.assertRaises(WorkspaceError): self.ws.read(self.sid)

    def test_demo_locked(self):
        self.p.update(input_mode='demo',title_source='latest_job')
        b=self.start()
        with self.assertRaises(WorkspaceError): self.change(b)

    def test_bad_edit(self):
        b=self.start()
        with self.assertRaises(WorkspaceError): self.change(b,' ')
        self.assertEqual(self.ws.read(self.sid)[0],b)

    def test_race(self):
        b=self.start()
        with ThreadPoolExecutor(2) as pool:
            calls=[pool.submit(self.change,b,v) for v in ('Chef','Designer')]
        self.assertEqual(sum(isinstance(f.exception(),WorkspaceError) for f in calls),1)

    def test_selection(self):
        b=self.change(self.start())
        self.ws.publish(self.sid,b,self.bundle)
        with self.assertRaises(WorkspaceError): self.ws.set_downstream(self.sid,b,'selected_job_id','outside')

    def test_overlap(self):
        b=self.change(self.start())
        self.bundle['careers']['career_opportunities']=self.rows
        with self.assertRaises(WorkspaceError): self.ws.publish(self.sid,b,self.bundle)

    def test_empty(self):
        b=self.change(self.start())
        self.rows.clear()
        self.ws.publish(self.sid,b,self.bundle)
        self.assertIn('bundle',self.ws.results(self.sid,b))

    def test_stale_course(self):
        b=self.change(self.start())
        self.ws.publish(self.sid,b,self.bundle)
        self.change(b,'Analyst')
        with self.assertRaises(WorkspaceError): self.ws.set_downstream(self.sid,b,'learning',[])

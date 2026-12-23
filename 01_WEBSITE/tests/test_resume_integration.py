"""Use a temporary session DB. Private reference data remains outside the repository."""
import hashlib
import io
import os
from pathlib import Path
import re
import secrets
import tempfile
import unittest

from app import create_app
from app.resume.services import DEFAULT_DEMO_RESUMES, validate_title
from app.shared.recommendation_adapter import build_external_job_input


def token(client):
    body=client.get('/resume/upload').data
    return re.search(rb'name="csrf_token" value="([a-f0-9]{64})"',body)[1].decode()


def app_for(tmp,root=None):
    return create_app(dict(TESTING=True, SECRET_KEY=secrets.token_hex(32),
                           SESSION_DATABASE_NAME=str(Path(tmp)/'test.db'), RESUME_DATA_DIR=root))


class PublicTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.client=app_for(tmp.name).test_client()

    def test_no_data(self):
        self.assertEqual(self.client.post('/resume/demo',data={'csrf_token':token(self.client)}).status_code,503)

    def test_csrf(self):
        token(self.client)
        for path in ('demo','upload','reset','title','find-jobs'):
            with self.subTest(path=path):
                self.assertEqual(self.client.post('/resume/'+path).status_code,403)

    def test_layout(self):
        page=self.client.get('/resume/upload')
        self.assertIn(b'/resume/static/resume/resume.css',page.data)
        self.assertIn(b'/resume/static/resume/resume.js',page.data)
        self.assertEqual(page.data.count(b'name="csrf_token"'),2)
        with self.client.get('/resume/static/resume/resume.css') as r:
            self.assertEqual(r.status_code,200)

    def test_private_api(self):
        self.assertEqual(self.client.get('/resume/api/profile').status_code,404)

    def test_oversized(self):
        token(self.client)
        self.assertEqual(self.client.post('/resume/upload',data=b'x'*(11*1024*1024),
                     content_type='application/x-www-form-urlencoded').status_code,413)


@unittest.skipUnless(os.environ.get('NX10_TEST_ROOT') and os.environ.get('NX10_TEST_PDF'),
                     'Requires verified local operational data and synthetic PDF')
class ResumeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp=tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.app=app_for(tmp.name,os.environ['NX10_TEST_ROOT'])
        cls.pdf=Path(os.environ['NX10_TEST_PDF']).read_bytes()
        if hashlib.sha256(cls.pdf).hexdigest()!='9353748cca3993425574591607439bb5446ccb341aa6e67c1de3ae16a7a3c08c':
            raise ValueError('Use the approved synthetic PDF only')
        if not cls.app.extensions['resume_verification']:
            raise ValueError('Resume data verification failed')

    def setUp(self):
        self.c=self.app.test_client()
        self.t=token(self.c)

    def post(self,path,**kw):
        return self.c.post('/resume/'+path,data=dict(csrf_token=self.t,**kw))

    def api(self):
        return self.c.get('/resume/api/profile').get_json()

    def upload(self):
        r=self.post('upload',resume_file=(io.BytesIO(self.pdf),'sample.pdf'))
        self.assertEqual(r.status_code,303)
        self.assertEqual(self.c.get('/resume/profile').status_code,200)

    def test_demos(self):
        for rid,_,_ in DEFAULT_DEMO_RESUMES:
            with self.subTest(resume=rid):
                self.t=token(self.c)
                self.assertEqual(self.post('demo',demo_id=rid).status_code,303)
                self.assertEqual(self.c.get('/resume/profile').status_code,200)
                self.assertEqual(self.api()['resume_id'],rid)

    def test_demo_locked(self):
        self.post('demo',demo_id=DEFAULT_DEMO_RESUMES[0][0])
        self.assertEqual(self.post('title',revision='1',professional_title='Accountant').status_code,403)

    def test_invalid_upload(self):
        self.assertEqual(self.post('upload',resume_file=(io.BytesIO(b'bad'),'a.pdf')).status_code,400)
        self.assertEqual(self.post('demo',demo_id='invalid').status_code,400)

    def test_option_b(self):
        self.upload()
        before=self.api()
        self.assertEqual(len(before['accepted_esco_uris']),7)
        self.assertIsNone(before['professional_title'])
        self.assertEqual(self.post('title',revision='1',professional_title='Data Analyst').status_code,303)
        after=self.api()
        self.assertEqual(after['title_source'],'user_provided')
        self.assertEqual(after['profile_revision'],2)
        self.assertEqual(after['extraction_status'],'limited')
        self.assertEqual(after['accepted_esco_uris'],before['accepted_esco_uris'])
        with self.c.session_transaction() as cookie:
            sid=cookie['session_id']
            self.assertNotIn('resume_id',cookie)
        binding,p=self.app.extensions['workspace_store'].read(sid)
        row=build_external_job_input(p,self.app.extensions['session_store'].get(sid),
            owner_session_id=binding.session_id,current_revision=binding.profile_revision,
            approved_snapshot=binding.data_snapshot,verified_manifest=self.app.extensions['resume_verification'],
            processing_succeeded=True,validate_title=validate_title)
        self.assertEqual(row['professional_title'],'Data Analyst')
        self.assertEqual(row['primary_onet_soc'],'')
        self.assertEqual(self.post('title',revision='1',professional_title='Old Title').status_code,409)
        self.post('title',revision='2',professional_title='Data Analyst')
        self.assertEqual(self.api()['profile_revision'],2)

    def test_isolation_reset(self):
        self.upload()
        other=self.app.test_client()
        token(other)
        self.assertEqual(other.get('/resume/api/profile').status_code,404)
        self.assertEqual(other.post('/resume/reset',data=dict(csrf_token=self.t)).status_code,403)
        self.assertEqual(self.post('reset').status_code,303)
        self.assertEqual(self.c.get('/resume/api/profile').status_code,404)

    def test_replace(self):
        self.upload()
        old=self.api()['resume_id']
        self.upload()
        self.assertNotEqual(self.api()['resume_id'],old)
        self.assertEqual(self.post('reset').status_code,403)

    def test_validation(self):
        self.upload()
        self.post('title',revision='1',professional_title='<script>')
        self.assertEqual(self.api()['profile_revision'],1)
        self.assertEqual(self.post('find-jobs').location,'/resume/profile')

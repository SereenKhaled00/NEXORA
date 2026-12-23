"""Register the approved resume services against the shared workspace."""
import io
import json
import os
from pathlib import Path

from flask import Blueprint, Request
from app.shared.data_integrity import DataIntegrityError, verify_manifest

resume_bp = Blueprint('resume', __name__, url_prefix='/resume', template_folder='templates',
                      static_folder='static', static_url_path='/static')


class ResumeRequest(Request):
    def _get_file_stream(self, *args, **kwargs):
        if self.blueprint == 'resume':
            return io.BytesIO()
        return super()._get_file_stream(*args, **kwargs)


def init_resume(app):
    from . import parser_adapter as pa
    app.request_class = ResumeRequest
    app.extensions['resume_verification'] = None
    try:
        root = app.config.get('RESUME_DATA_DIR')
        if not root and not app.testing:
            default = Path.home()/'NEXORA_INTEGRATION_LAB'/'NEXORA_PATHS_562a4a8.json'
            cfg = Path(os.environ.get('NEXORA_PATHS_FILE') or default)
            root = json.loads(cfg.read_text(encoding='utf-8-sig'))['RESUME_DATA_DIR']
        if not root:
            return
        root = Path(root).resolve()
        result = verify_manifest(root, Path(__file__).with_name('resume_manifest.json'))
        if not result['passed'] or result['verified_files'] != 19:
            return
        pa.init_engine(root, root/'processed')
        app.extensions['resume_verification'] = result
    except (OSError, ValueError, KeyError, TypeError, DataIntegrityError, pa.EngineUnavailable):
        return


from . import routes

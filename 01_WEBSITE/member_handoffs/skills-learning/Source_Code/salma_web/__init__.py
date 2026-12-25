"""Independent Salma preview with injectable provider for later shared integration."""
def create_preview_app(provider=None, mode='mock'):
    from flask import Flask, redirect, url_for
    from .skills import create_skills_blueprint
    from .preview_data import mock_gap
    from .learning import create_learning_blueprint
    from .runtime_modes import demo_gap
    if mode not in ('mock','demo','external','operational'):
        raise ValueError('Invalid mode')
    if provider is None:
        if mode in ('external','operational'): raise ValueError(f'{mode.capitalize()} mode needs a candidate provider')
        provider = mock_gap if mode == 'mock' else demo_gap
    app = Flask(__name__, static_folder=None)
    if mode == 'operational':
        from flask import request, abort
        @app.before_request
        def reject_candidate_override():
            if 'resume_id' in request.args:
                abort(400, description='Candidate is fixed by the local preview process')
    app.register_blueprint(create_skills_blueprint(provider, mode=mode))
    app.register_blueprint(create_learning_blueprint(provider, mode=mode))
    @app.get('/')
    def index():
        return redirect(url_for('salma_skills.skills_page'))
    return app

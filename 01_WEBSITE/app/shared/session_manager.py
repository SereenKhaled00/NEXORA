from flask import current_app, session


SESSION_ID_KEY = "session_id"


def get_session_store():
    return current_app.extensions["session_store"]


def get_session_context():
    session_id = session.get(SESSION_ID_KEY)

    if not isinstance(session_id, str) or not session_id:
        return None

    return get_session_store().get(session_id)


def ensure_session():
    context = get_session_context()

    if context is not None:
        return context

    session.clear()

    context = get_session_store().create()

    session[SESSION_ID_KEY] = context["session_id"]

    return context


def reset_session():
    session_id = session.get(SESSION_ID_KEY)

    if isinstance(session_id, str) and session_id:
        get_session_store().delete(session_id)
        current_app.extensions["workspace_store"].forget(session_id)

    session.clear()

    return ensure_session()
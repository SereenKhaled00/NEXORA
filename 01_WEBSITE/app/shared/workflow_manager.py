from app.shared.session_manager import (
    get_session_context,
    get_session_store
)

from app.shared.workflow import (
    WorkflowService,
    WorkflowStateError
)


def _require_current_session():
    context = get_session_context()

    if context is None:
        raise WorkflowStateError(
            "An active session is required."
        )

    return context


def get_workflow_context():
    return get_session_context()


def start_current_workflow(
    input_mode,
    data_snapshot,
    resume_id=None
):
    context = _require_current_session()

    workflow = WorkflowService(get_session_store())

    return workflow.begin(
        session_id=context["session_id"],
        input_mode=input_mode,
        data_snapshot=data_snapshot,
        resume_id=resume_id
    )


def bind_current_external_resume(resume_id):
    context = _require_current_session()

    workflow = WorkflowService(get_session_store())

    return workflow.bind_external_resume(
        session_id=context["session_id"],
        resume_id=resume_id
    )


def finish_current_workflow(outcome):
    context = _require_current_session()

    workflow = WorkflowService(get_session_store())

    return workflow.finish(
        session_id=context["session_id"],
        outcome=outcome
    )
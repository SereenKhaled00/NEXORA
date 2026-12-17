from flask import render_template

from werkzeug.exceptions import HTTPException


ERROR_DETAILS = {
    400: {
        "title": "Bad Request",
        "message": (
            "Your request could not be processed. "
            "Please check your input and try again."
        )
    },
    403: {
        "title": "Access Denied",
        "message": (
            "You do not have permission to access "
            "this resource or perform this action."
        )
    },
    404: {
        "title": "Page Not Found",
        "message": (
            "The page you are looking for could "
            "not be found. Please return to the "
            "homepage to continue."
        )
    },
    500: {
        "title": "Internal Server Error",
        "message": (
            "An unexpected error occurred. "
            "Please try again later."
        )
    }
}


def render_error_page(error):

    error_code = (
        error.code
        if isinstance(error, HTTPException)
        else 500
    )

    details = ERROR_DETAILS.get(
        error_code,
        ERROR_DETAILS[500]
    )

    response = (
        error.get_response()
        if isinstance(error, HTTPException)
        else None
    )

    try:

        content = render_template(
            "error.html",
            error_code=error_code,
            error_title=details["title"],
            error_message=details["message"]
        )

        content_type = "text/html; charset=utf-8"

    except Exception:

        content = (
            f"{error_code} - {details['title']}\n\n"
            f"{details['message']}"
        )

        content_type = "text/plain; charset=utf-8"

    if response is None:

        return (
            content,
            error_code,
            {"Content-Type": content_type}
        )

    response.set_data(content)
    response.content_type = content_type

    return response


def register_error_handlers(app):

    for error_code in ERROR_DETAILS:

        app.register_error_handler(
            error_code,
            render_error_page
        )
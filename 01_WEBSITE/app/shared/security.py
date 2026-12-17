from flask import request


def apply_security_headers(response):

    response.headers["X-Content-Type-Options"] = (
        "nosniff"
    )

    response.headers["X-Frame-Options"] = (
        "DENY"
    )

    response.headers["Referrer-Policy"] = (
        "no-referrer"
    )

    response.headers["Permissions-Policy"] = (
        "camera=(), microphone=(), geolocation=()"
    )

    if (
        request.endpoint != "static"
        or response.status_code >= 400
    ):
        response.headers["Cache-Control"] = (
            "no-store, no-cache, max-age=0, must-revalidate"
        )

        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"

    return response
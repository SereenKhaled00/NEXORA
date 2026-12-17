import argparse
import os
import secrets

from app import create_app


def build_local_app():
    secret_key = (
        os.environ.get("NEXORA_SECRET_KEY")
        or secrets.token_urlsafe(48)
    )

    return create_app({
        "SECRET_KEY": secret_key,
        "DEBUG": False,
        "TESTING": False
    })


def main():
    parser = argparse.ArgumentParser(
        description="NEXORA local development launcher"
    )

    parser.add_argument(
        "--check",
        action="store_true",
        help="Validate application startup without starting the server"
    )

    args = parser.parse_args()

    app = build_local_app()

    if args.check:
        with app.test_client() as client:
            response = client.get("/health")

        if (
            response.status_code != 200
            or response.get_json() != {
                "application": "NEXORA",
                "status": "ok"
            }
        ):
            print("Application Startup Check: FAIL")
            return 1

        print("Application Startup Check: PASS")
        print("Health Endpoint: PASS")

        return 0

    print("NEXORA local development server")
    print("Open http://127.0.0.1:5000")
    print("Press Ctrl+C to stop the server")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        use_reloader=False
    )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
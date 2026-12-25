"""Start the Digital Library API server.

Works from any folder:

    py backend/start_server.py
    py backend/start_server.py --reload
    py backend/start_server.py --port 8000
"""

import argparse
import os
import sys

BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Digital Library API server.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--reload", action="store_true", help="reload when code changes")
    args = parser.parse_args()

    # The app reads ./dev.db and ./.env relative to the backend folder.
    os.chdir(BACKEND_DIR)
    if BACKEND_DIR not in sys.path:
        sys.path.insert(0, BACKEND_DIR)

    import uvicorn

    uvicorn.run("app.main:app", host=args.host, port=args.port, reload=args.reload)


if __name__ == "__main__":
    main()

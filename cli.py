import argparse
import sqlite3
from getpass import getpass
from typing import assert_never

import uvicorn

from business.results import Success, UserNotFound
from endpoints import closing_connection, get_settings, user_service
from persistence.migration import migrate

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        prog="podcasticot",
        description="rss podcast aggregation web server",
    )
    parser.add_argument("command")
    parser.add_argument("--reload", action="store_true")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    match args.command:
        case "serve":
            uvicorn.run(
                "endpoints:app",
                host=args.host,
                port=args.port,
                reload=args.reload,
                # before incrementing worker count consider impacts on :
                # - sqlite connection reuse
                workers=1,
            )
        case "migrate":
            connection = sqlite3.connect(get_settings().db_connection_string)
            migrate(connection)
            connection.close()
            print("Applied migrations")
        case "setpass":
            email = input("user email:")
            password = getpass("new password:")
            with closing_connection() as connection:
                service = user_service(connection=connection)
                result = service.set_user_password(
                    user_email=email, new_password=password
                )
                match result:
                    case Success():
                        print("Set new password")
                    case UserNotFound():
                        print("User not found")
                    case _:
                        assert_never(result)
        case _:
            parser.print_help()

import os

import psycopg
from psycopg import sql


def initialize_database():
    app_user = os.environ["DB_APP_USER"]
    app_password = os.environ["DB_APP_PASSWORD"]

    with psycopg.connect(
        host=os.environ["DB_HOST"],
        port=os.environ.get("DB_PORT", "5432"),
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        sslmode=os.environ.get("DB_SSLMODE", "verify-full"),
    ) as connection:
        with connection.cursor() as cursor:

            # Enable pgvector
            cursor.execute(
                "CREATE EXTENSION IF NOT EXISTS vector"
            )

            # Check whether the application role exists
            cursor.execute(
                "SELECT 1 FROM pg_roles WHERE rolname = %s",
                (app_user,),
            )

            if cursor.fetchone() is None:
                cursor.execute(
                    sql.SQL(
                        "CREATE ROLE {} WITH LOGIN PASSWORD {}"
                    ).format(
                        sql.Identifier(app_user),
                        sql.Literal(app_password),
                    )
                )
                print("Application database user created.")
            else:
                print("Application database user already exists.")

            role = sql.Identifier(app_user)

            # Grant database access
            cursor.execute(
                sql.SQL(
                    "GRANT CONNECT ON DATABASE {} TO {}"
                ).format(
                    sql.Identifier(os.environ["DB_NAME"]),
                    role,
                )
            )

            # Grant schema access
            cursor.execute(
                sql.SQL(
                    "GRANT USAGE ON SCHEMA public TO {}"
                ).format(role)
            )

            # Grant permissions on existing tables
            cursor.execute(
                sql.SQL(
                    "GRANT SELECT, INSERT, UPDATE, DELETE "
                    "ON ALL TABLES IN SCHEMA public TO {}"
                ).format(role)
            )

            # Grant permissions on existing sequences
            cursor.execute(
                sql.SQL(
                    "GRANT USAGE, SELECT "
                    "ON ALL SEQUENCES IN SCHEMA public TO {}"
                ).format(role)
            )

            # Grant permissions on future tables
            cursor.execute(
                sql.SQL(
                    "ALTER DEFAULT PRIVILEGES IN SCHEMA public "
                    "GRANT SELECT, INSERT, UPDATE, DELETE "
                    "ON TABLES TO {}"
                ).format(role)
            )

            # Grant permissions on future sequences
            cursor.execute(
                sql.SQL(
                    "ALTER DEFAULT PRIVILEGES IN SCHEMA public "
                    "GRANT USAGE, SELECT ON SEQUENCES TO {}"
                ).format(role)
            )

    print("Database initialization completed successfully.")


if __name__ == "__main__":
    initialize_database()
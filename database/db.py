
import mysql.connector
import os
from urllib.parse import urlparse, unquote


def get_db_connection():
    # Railway connection URL, if configured
    database_url = (
        os.environ.get("DATABASE_URL")
        or os.environ.get("MYSQL_URL")
    )

    if database_url:
        url = urlparse(database_url)

        connection = mysql.connector.connect(
            host=url.hostname,
            port=url.port or 3306,
            user=unquote(url.username) if url.username else None,
            password=unquote(url.password) if url.password else None,
            database=unquote(url.path.lstrip("/")),
        )

    else:
        # Railway individual variables or local environment variables
        host = os.environ.get("MYSQLHOST")
        user = os.environ.get("MYSQLUSER")
        password = os.environ.get("MYSQLPASSWORD")
        database = os.environ.get("MYSQLDATABASE")
        port = os.environ.get("MYSQLPORT", "3306")

        if not all([host, user, password, database]):
            raise RuntimeError(
                "Database configuration missing. "
                "Check Railway MySQL environment variables."
            )

        connection = mysql.connector.connect(
            host=host,
            port=int(port),
            user=user,
            password=password,
            database=database
        )

    return connection

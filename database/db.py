
import mysql.connector
import os
from urllib.parse import urlparse, unquote


def get_db_connection():
    database_url = (
        os.environ.get("DATABASE_URL")
        or os.environ.get("MYSQL_URL")
    )

    if not database_url:
        raise RuntimeError(
            "DATABASE_URL and MYSQL_URL are both missing. "
            "Check Railway variable references and deployment."
        )

    url = urlparse(database_url)

    if not all([url.hostname, url.username, url.password,
                url.path.lstrip("/")]):
        raise RuntimeError(
            "Database URL exists but is incomplete or invalid."
        )

    return mysql.connector.connect(
        host=url.hostname,
        port=url.port or 3306,
        user=unquote(url.username),
        password=unquote(url.password),
        database=unquote(url.path.lstrip("/"))
    )

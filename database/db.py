import mysql.connector
import os
from urllib.parse import urlparse, unquote


def get_db_connection():
    database_url = os.environ.get("DATABASE_URL")
    print("DATABASE_URL exists:", bool(database_url))

    if database_url:
        url = urlparse(database_url)

        connection = mysql.connector.connect(
            host=url.hostname,
            port=url.port or 3306,
            user=unquote(url.username),
            password=unquote(url.password),
            database=url.path.lstrip("/")
        )

    else:
        # Local development connection
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="shirisha@2007",
            database="skill_gap_analyzer"
        )

    return connection

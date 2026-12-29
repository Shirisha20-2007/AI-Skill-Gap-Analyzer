import mysql.connector
import os
from urllib.parse import urlparse, unquote
from dotenv import load_dotenv

load_dotenv()


def get_db_connection():

    database_url = (
        os.environ.get("DATABASE_URL")
        or os.environ.get("MYSQL_URL")
    )

    if database_url:
        url = urlparse(database_url)

        return mysql.connector.connect(
            host=url.hostname,
            port=url.port or 3306,
            user=unquote(url.username),
            password=unquote(url.password),
            database=unquote(url.path.lstrip("/"))
        )

    # Fallback to individual Railway variables
    host = os.environ.get("MYSQLHOST")
    port = os.environ.get("MYSQLPORT", "3306")
    user = os.environ.get("MYSQLUSER")
    password = os.environ.get("MYSQLPASSWORD")
    database = os.environ.get("MYSQLDATABASE")

    missing = [
        name for name, value in {
            "MYSQLHOST": host,
            "MYSQLPORT": port,
            "MYSQLUSER": user,
            "MYSQLPASSWORD": password,
            "MYSQLDATABASE": database
        }.items() if not value
    ]
    
    # Diagnostic: check which variables Railway provides
    for name in [
        "MYSQLHOST",
        "MYSQLPORT",
        "MYSQLUSER",
        "MYSQLPASSWORD",
        "MYSQLDATABASE"
    ]:
        print(f"{name} available:", bool(os.environ.get(name)))

    if missing:
        raise RuntimeError(
            "Missing database variables: " + ", ".join(missing)
        )


    return mysql.connector.connect(
        host=host,
        port=int(port),
        user=user,
        password=password,
        database=database
    )

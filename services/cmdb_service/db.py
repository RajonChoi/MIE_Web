import os
from dataclasses import dataclass

import pandas as pd

SAMPLE_ROWS = [
    {
        "asset_id": "CMDB-1001",
        "hostname": "web-prd-01",
        "ip": "10.10.1.21",
        "service": "Portal",
        "environment": "PRD",
        "owner": "Minjun Kim",
        "location": "Seoul IDC A-12",
        "status": "active",
        "os": "Ubuntu 22.04",
        "last_checked": "2026-06-01",
    },
    {
        "asset_id": "CMDB-1002",
        "hostname": "web-prd-02",
        "ip": "10.10.1.22",
        "service": "Portal",
        "environment": "PRD",
        "owner": "Minjun Kim",
        "location": "Seoul IDC A-13",
        "status": "active",
        "os": "Ubuntu 22.04",
        "last_checked": "2026-06-01",
    },
    {
        "asset_id": "CMDB-1003",
        "hostname": "api-stg-01",
        "ip": "10.20.4.31",
        "service": "API Gateway",
        "environment": "STG",
        "owner": "Jieun Lee",
        "location": "Seoul IDC B-07",
        "status": "maintenance",
        "os": "Rocky Linux 9",
        "last_checked": "2026-05-28",
    },
    {
        "asset_id": "CMDB-1004",
        "hostname": "db-prd-01",
        "ip": "10.30.8.11",
        "service": "Customer DB",
        "environment": "PRD",
        "owner": "Seoyeon Park",
        "location": "Busan DR C-03",
        "status": "active",
        "os": "RHEL 8.9",
        "last_checked": "2026-05-30",
    },
    {
        "asset_id": "CMDB-1005",
        "hostname": "batch-dev-01",
        "ip": "10.40.2.44",
        "service": "Batch",
        "environment": "DEV",
        "owner": "Doyun Choi",
        "location": "Seoul Lab D-01",
        "status": "active",
        "os": "Windows Server 2022",
        "last_checked": "2026-05-22",
    },
    {
        "asset_id": "CMDB-1006",
        "hostname": "msg-prd-01",
        "ip": "10.50.6.18",
        "service": "Messenger",
        "environment": "PRD",
        "owner": "Harin Jung",
        "location": "Seoul IDC A-21",
        "status": "active",
        "os": "Ubuntu 20.04",
        "last_checked": "2026-06-03",
    },
]


@dataclass
class CmdbDbSettings:
    host: str = os.getenv("CMDB_PG_HOST", "")
    port: int = int(os.getenv("CMDB_PG_PORT", "5432"))
    database: str = os.getenv("CMDB_PG_DATABASE", "")
    user: str = os.getenv("CMDB_PG_USER", "")
    password: str = os.getenv("CMDB_PG_PASSWORD", "")
    schema: str = os.getenv("CMDB_PG_SCHEMA", "public")
    table: str = os.getenv("CMDB_PG_TABLE", "cmdb_assets")
    sql_query: str = os.getenv("CMDB_PG_SQL_QUERY", "").strip()

    @property
    def is_configured(self) -> bool:
        return all([self.host, self.database, self.user, self.password])


def get_settings() -> CmdbDbSettings:
    return CmdbDbSettings()


def get_sample_dataframe() -> pd.DataFrame:
    return pd.DataFrame(SAMPLE_ROWS)


def get_sample_columns() -> list[str]:
    return list(get_sample_dataframe().columns)


def read_cmdb_columns() -> tuple[list[str], str]:
    settings = get_settings()
    if not settings.is_configured:
        return get_sample_columns(), "sample"

    try:
        import psycopg
    except ImportError:
        return get_sample_columns(), "sample-no-driver"

    query = """
        select column_name
        from information_schema.columns
        where table_schema = %s and table_name = %s
        order by ordinal_position
    """

    try:
        with psycopg.connect(
            host=settings.host,
            port=settings.port,
            dbname=settings.database,
            user=settings.user,
            password=settings.password,
        ) as conn:
            with conn.cursor() as cur:
                cur.execute(query, (settings.schema, settings.table))
                rows = cur.fetchall()
    except Exception:
        return get_sample_columns(), "sample-db-error"

    columns = [row[0] for row in rows]
    if not columns:
        return get_sample_columns(), "sample-empty-schema"
    return columns, "postgres"


def quote_identifier(identifier: str) -> str:
    return '"' + identifier.replace('"', '""') + '"'


def read_cmdb_dataframe() -> tuple[pd.DataFrame, str]:
    settings = get_settings()
    if not settings.is_configured:
        return get_sample_dataframe(), "sample"

    try:
        import psycopg
    except ImportError:
        return get_sample_dataframe(), "sample-no-driver"

    if settings.sql_query:
        sql = settings.sql_query
    else:
        sql = (
            f"select * from {quote_identifier(settings.schema)}."
            f"{quote_identifier(settings.table)}"
        )

    try:
        with psycopg.connect(
            host=settings.host,
            port=settings.port,
            dbname=settings.database,
            user=settings.user,
            password=settings.password,
        ) as conn:
            df = pd.read_sql(sql, conn)
    except Exception:
        return get_sample_dataframe(), "sample-db-error"

    return df, "postgres"

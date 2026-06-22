import re

import pandas as pd

SEARCH_FIELDS = [
    {
        "name": "keyword",
        "label": "Global Search",
        "placeholder": "host, IP, service, owner",
        "column": None,
    },
    {
        "name": "hostname",
        "label": "Hostname",
        "placeholder": "web-prd-01",
        "column": "hostname",
    },
    {
        "name": "service",
        "label": "Service",
        "placeholder": "Portal",
        "column": "service",
    },
    {
        "name": "owner",
        "label": "Owner",
        "placeholder": "Minjun Kim",
        "column": "owner",
    },
    {
        "name": "environment",
        "label": "Environment",
        "placeholder": "PRD, STG, DEV",
        "column": "environment",
    },
    {
        "name": "status",
        "label": "Status",
        "placeholder": "active, maintenance",
        "column": "status",
    },
]


def normalize_filters(
    keyword: str = "",
    hostname: str = "",
    service: str = "",
    owner: str = "",
    environment: str = "",
    status: str = "",
) -> dict[str, str]:
    return {
        "keyword": keyword.strip(),
        "hostname": hostname.strip(),
        "service": service.strip(),
        "owner": owner.strip(),
        "environment": environment.strip(),
        "status": status.strip(),
    }


def prepare_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    working_df = df.copy()
    for column in working_df.columns:
        working_df[column] = working_df[column].astype("string")
    working_df["_row_text"] = working_df.fillna("").agg(" ".join, axis=1)
    return working_df


def build_empty_records(columns: list[str]) -> list[dict[str, str]]:
    return []


def apply_basic_filters(
    df: pd.DataFrame,
    filters: dict[str, str],
) -> tuple[pd.DataFrame, list[str], str]:
    working_df = prepare_dataframe(df)
    query_steps: list[str] = ["df = source_df.copy()"]

    for field in SEARCH_FIELDS:
        value = filters.get(field["name"], "")
        if not value:
            continue

        escaped_value = value.replace("\\", "\\\\").replace('"', '\\"')
        column = field["column"]
        if column is None:
            mask = working_df["_row_text"].str.contains(
                value,
                case=False,
                na=False,
                regex=False,
            )
            working_df = working_df[mask]
            query_steps.append(
                'df = df[df["_row_text"].str.contains("'
                + escaped_value
                + '", case=False, na=False, regex=False)]'
            )
            continue

        mask = working_df[column].str.contains(
            value,
            case=False,
            na=False,
            regex=False,
        )
        working_df = working_df[mask]
        query_steps.append(
            f'df = df[df["{column}"].str.contains("{escaped_value}", '
            "case=False, na=False, regex=False)]"
        )

    result_df = working_df.drop(columns="_row_text", errors="ignore")
    query_text = "\n".join(query_steps) if len(query_steps) > 1 else "df = source_df.copy()"
    return result_df, query_steps, query_text


def detect_column(message: str, columns: list[str], aliases: dict[str, str]) -> str | None:
    lowered = message.lower()
    for alias, column in aliases.items():
        if alias in lowered and column in columns:
            return column
    for column in columns:
        if column.lower() in lowered:
            return column
    return None


def try_extract_value(message: str, token: str) -> str | None:
    patterns = [
        rf"{token}\s*[:=]\s*([a-zA-Z0-9_.\- ]+)",
        rf"{token}\s+(?:is|=|equals|contains)\s+([a-zA-Z0-9_.\- ]+)",
    ]
    for pattern in patterns:
        match = re.search(pattern, message, re.IGNORECASE)
        if match:
            return match.group(1).strip().strip('"').strip("'")
    return None


def build_ai_plan(message: str, df: pd.DataFrame) -> dict:
    lowered = message.lower()
    columns = list(df.columns)
    aliases = {
        "host": "hostname",
        "hostname": "hostname",
        "service": "service",
        "owner": "owner",
        "environment": "environment",
        "env": "environment",
        "status": "status",
        "os": "os",
        "ip": "ip",
        "location": "location",
        "last checked": "last_checked",
        "last_checked": "last_checked",
    }

    plan = {
        "filters": [],
        "group_by": None,
        "sort_by": None,
        "ascending": True,
        "select": [],
        "limit": None,
    }

    if "count by" in lowered or "group by" in lowered or "별 건수" in message or "집계" in message:
        column = detect_column(message, columns, aliases)
        if column:
            plan["group_by"] = column

    if "latest" in lowered or "recent" in lowered or "내림차순" in message or "descending" in lowered:
        sort_column = detect_column(message, columns, aliases) or "last_checked"
        if sort_column in columns:
            plan["sort_by"] = sort_column
            plan["ascending"] = False
    elif "오름차순" in message or "ascending" in lowered:
        sort_column = detect_column(message, columns, aliases) or "last_checked"
        if sort_column in columns:
            plan["sort_by"] = sort_column
            plan["ascending"] = True

    for alias, column in aliases.items():
        if column not in columns:
            continue
        value = try_extract_value(message, alias)
        if value:
            plan["filters"].append(
                {"column": column, "operator": "contains", "value": value}
            )

    if not plan["filters"]:
        unique_candidates = [
            column for column in columns
            if df[column].nunique(dropna=True) <= 20
        ]
        for column in unique_candidates:
            uniques = df[column].dropna().astype(str).unique().tolist()
            for value in uniques:
                if value and value.lower() in lowered:
                    plan["filters"].append(
                        {"column": column, "operator": "eq", "value": value}
                    )

    if "show columns" in lowered or "select columns" in lowered or "컬럼" in message:
        selected = []
        for alias, column in aliases.items():
            if alias in lowered and column in columns and column not in selected:
                selected.append(column)
        if selected:
            plan["select"] = selected

    match = re.search(r"top\s+(\d+)", lowered)
    if match:
        plan["limit"] = int(match.group(1))

    return plan


def apply_ai_plan(df: pd.DataFrame, plan: dict) -> tuple[pd.DataFrame, str, list[str]]:
    working_df = prepare_dataframe(df)
    query_steps = ["df = source_df.copy()"]

    for filter_item in plan["filters"]:
        column = filter_item["column"]
        operator = filter_item["operator"]
        value = str(filter_item["value"])
        escaped_value = value.replace("\\", "\\\\").replace('"', '\\"')

        if operator == "eq":
            mask = working_df[column].str.lower() == value.lower()
            working_df = working_df[mask]
            query_steps.append(
                f'df = df[df["{column}"].str.lower() == "{value.lower()}"]'
            )
        else:
            mask = working_df[column].str.contains(
                value,
                case=False,
                na=False,
                regex=False,
            )
            working_df = working_df[mask]
            query_steps.append(
                f'df = df[df["{column}"].str.contains("{escaped_value}", '
                "case=False, na=False, regex=False)]"
            )

    result_df = working_df.drop(columns="_row_text", errors="ignore")

    if plan["group_by"]:
        group_column = plan["group_by"]
        result_df = (
            result_df.groupby(group_column, dropna=False)
            .size()
            .reset_index(name="row_count")
        )
        query_steps.append(
            f'df = df.groupby("{group_column}", dropna=False).size().reset_index(name="row_count")'
        )

    if plan["sort_by"] and plan["sort_by"] in result_df.columns:
        result_df = result_df.sort_values(
            by=plan["sort_by"],
            ascending=plan["ascending"],
        )
        query_steps.append(
            f'df = df.sort_values(by="{plan["sort_by"]}", ascending={plan["ascending"]})'
        )

    if plan["select"]:
        available = [column for column in plan["select"] if column in result_df.columns]
        if available:
            result_df = result_df[available]
            query_steps.append(f'df = df[{available!r}]')

    if plan["limit"]:
        result_df = result_df.head(plan["limit"])
        query_steps.append(f'df = df.head({plan["limit"]})')

    query_text = "\n".join(query_steps)
    return result_df, query_text, query_steps

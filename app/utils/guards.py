# app/utils/guards.py
# (Very simple SQL safety checks)

import re

_BLOCKLIST = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|TRUNCATE|GRANT|REVOKE|MERGE)\b",
    re.IGNORECASE,
)

def is_safe_select(sql: str) -> bool:
    """Allow single SELECT only, no semicolons (except optional trailing), and block DML/DDL."""
    if not sql:
        return False
    s = sql.strip().rstrip(";").strip()
    if not s.upper().startswith("SELECT"):
        return False
    if ";" in s:
        return False
    if _BLOCKLIST.search(s):
        return False
    # enforce LIMIT present
    if " limit " not in s.lower():
        return False
    return True

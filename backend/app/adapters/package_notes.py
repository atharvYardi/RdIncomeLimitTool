"""Writes the user-entered package details (client, case, created by, date) into the //NOTES header.

The desktop package builder already emits a ``//NOTES ... //END NOTES`` block with ``Name``, ``Date`` and
``Created By`` lines. This module only rewrites that block; the SQL section is never touched.
"""

from __future__ import annotations

import re
from datetime import date

from pydantic import BaseModel, Field

_MAX_LEN = 120
_NOTES_BLOCK = re.compile(r"(//NOTES\r?\n)(.*?)(//END NOTES)", re.DOTALL)


class PackageDetails(BaseModel):
    client_name: str = Field(default="", max_length=200)
    case_id: str = Field(default="", max_length=200)
    created_by: str = Field(default="", max_length=200)
    #: ISO date, yyyy-mm-dd
    creation_date: str = Field(default="", max_length=40)


def _clean(value: str) -> str:
    """Single line, no comment markers (so a value can never close the NOTES block), bounded length."""
    text = " ".join((value or "").split())
    text = text.replace("//", "/ /")
    return text[:_MAX_LEN].strip()


def _format_date(value: str) -> str:
    value = (value or "").strip()
    if not value:
        return ""
    try:
        return date.fromisoformat(value).strftime("%m/%d/%Y")
    except ValueError:
        return _clean(value)


def apply_package_details(sql: str, details: PackageDetails | None) -> str:
    """Return ``sql`` with the details merged into its //NOTES block (unchanged when nothing was entered)."""
    if details is None:
        return sql
    client = _clean(details.client_name)
    case_id = _clean(details.case_id)
    created_by = _clean(details.created_by)
    when = _format_date(details.creation_date)
    if not (client or case_id or created_by or when):
        return sql

    match = _NOTES_BLOCK.search(sql)
    if not match:
        return sql

    out: list[str] = []
    for line in match.group(2).splitlines(keepends=True):
        eol = "\r\n" if line.endswith("\r\n") else "\n" if line.endswith("\n") else ""
        key = line.strip().split(":", 1)[0].strip().lower()
        if key == "date" and when:
            out.append(f"  Date        : {when}{eol}")
        elif key == "created by" and created_by:
            out.append(f"  Created By  : {created_by}{eol}")
        else:
            out.append(line)
        if key == "name":
            if client:
                out.append(f"  Client      : {client}{eol or chr(10)}")
            if case_id:
                out.append(f"  Case ID     : {case_id}{eol or chr(10)}")

    return sql[: match.start(2)] + "".join(out) + sql[match.end(2) :]

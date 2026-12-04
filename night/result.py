"""Classify Claude's transport result without interpreting its report."""

import json
import re
import sys
from decimal import Decimal, DecimalException, ROUND_CEILING, localcontext

_LIMIT = re.compile(
    r"\b(?:429|529)\b|usage limit|rate[ -]?limit|limit reached|hit your limit|"
    r"overloaded|too many requests|quota|(?:max[_ -])?budget",
    re.I,
)
_AUTH = re.compile(
    r"\b401\b|not logged in|/login|invalid api key|authentication|unauthorized",
    re.I,
)


def _object(value):
    try:
        data = json.loads(value, parse_float=Decimal, parse_int=Decimal)
    except (ValueError, DecimalException, RecursionError):
        return {}
    return data if isinstance(data, dict) else {}


def parse_output(stdout):
    data = _object(stdout.strip())
    if data:
        return data
    for line in reversed(stdout.splitlines()):
        data = _object(line)
        if data.get("type") == "result":
            return data
    return {}


def _cost(value):
    if not isinstance(value, Decimal) or not value.is_finite() or value < 0:
        return "-"
    try:
        with localcontext() as context:
            context.prec = len(value.as_tuple().digits)
            microdollars = value.scaleb(6).to_integral_value(rounding=ROUND_CEILING)
        return str(int(microdollars))
    except (ValueError, DecimalException):
        return "-"


def classify(exit_code, stdout, stderr):
    data = parse_output(stdout)
    cost = _cost(data.get("total_cost_usd"))
    if exit_code in (124, 137):
        return "timeout", cost
    if data.get("permission_denials", []) != []:
        return "error", cost
    if (exit_code == 0 and data.get("is_error") is False
            and data.get("subtype") == "success" and isinstance(data.get("result"), str)):
        return "ok", cost

    errors = data.get("errors", [])
    if isinstance(errors, list):
        errors = "\n".join(str(error) for error in errors)
    status = data.get("api_error_status")
    messages = "\n".join(str(part) for part in (data.get("subtype", ""), errors, stderr))
    if status in (429, 529, "429", "529") or _LIMIT.search(messages):
        return "limit", cost
    if status in (401, "401") or _AUTH.search(messages):
        return "auth", cost
    return "error", cost


if __name__ == "__main__":
    with open(sys.argv[2], encoding="utf-8", errors="replace") as errors:
        stdout = sys.stdin.buffer.read().decode("utf-8", errors="replace")
        print(*classify(int(sys.argv[1]), stdout, errors.read()), sep="\t")

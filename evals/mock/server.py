#!/usr/bin/env python3
"""Offline stand-in for the Runner MCP server.

Speaks MCP over stdio, lists the tools in tools.json, and answers from fixtures.
It never opens a network connection. MOCK_SCENARIO picks the fixtures and
MOCK_STATE names a JSON file that keeps the catalog and the call log, so a
conversation that restarts the server between turns sees the same store.
"""

import datetime as dt
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).parent
TOOLS = json.loads((HERE / "tools.json").read_text())
FIXTURES = json.loads((HERE / "fixtures.json").read_text())
SCENARIO = FIXTURES["scenarios"][os.environ["MOCK_SCENARIO"]]
STATE_PATH = Path(os.environ["MOCK_STATE"])
SCHEMAS = {tool["name"]: tool["inputSchema"] for tool in TOOLS}
PLAN_REFUSAL = "Storefront data is not available for your plan"


class ToolError(Exception):
    pass


def load_state():
    if STATE_PATH.exists():
        return json.loads(STATE_PATH.read_text())
    return {"products": SCENARIO.get("products", []), "jobs": {}, "calls": [], "timed_out": False}


def day(offset):
    return (dt.datetime.now(dt.timezone.utc).date() - dt.timedelta(days=offset)).isoformat()


def days_between(start, end):
    return [i for i in range(len(FIXTURES["orders"])) if start <= day(i) <= end]


def check_arguments(name, args):
    schema = SCHEMAS[name]
    known = schema.get("properties", {})
    unknown = sorted(set(args) - set(known))
    missing = sorted(set(schema.get("required", [])) - set(args))
    if unknown:
        raise ToolError(f"Invalid arguments for {name}: unrecognized keys {unknown}")
    if missing:
        raise ToolError(f"Invalid arguments for {name}: missing {missing}")
    for key, value in args.items():
        allowed = known[key].get("enum")
        if allowed and value not in allowed:
            raise ToolError(f"Invalid arguments for {name}: {key} must be one of {allowed}")
    if "store_id" in args and args["store_id"] not in {s["store_id"] for s in SCENARIO["stores"]}:
        raise ToolError("Pass a store_id from list_stores.")


def currency_rows(offset):
    revenue = FIXTURES["revenue"][offset]
    share = SCENARIO.get("eur_share", 0)
    rows = [("USD", round(revenue * (1 - share), 2), 1 - share)]
    if share:
        rows.append(("EUR", round(revenue * share, 2), share))
    return rows


def get_report(args):
    pipe = args["pipe"]
    if SCENARIO.get("limited") and pipe not in ("gmv", "orders"):
        return {"data": [], "measured": False, "note": FIXTURES["unmeasured_note"], "reason": "runner_pixel_not_installed", "rows": 0}
    window = {"24h": 1, "7d": 7, "30d": 30}.get(args.get("time_range"), 30)
    offsets = [i for i in range(len(FIXTURES["orders"])) if i < window]
    orders = sum(FIXTURES["orders"][i] for i in offsets)
    sessions = sum(FIXTURES["sessions"][i] for i in offsets)
    data = {
        "gmv": [{"time_group": day(i), "currency_code": c, "total_gmv": v} for i in offsets for c, v, _ in currency_rows(i)],
        "orders": [{"time_group": day(i), "order_count": FIXTURES["orders"][i]} for i in offsets],
        "cart_creation": [{"time_group": day(i), "cart_count": FIXTURES["carts"][i]} for i in offsets],
        "sessions": [{"unique_sessions": sessions, "visitors": round(sessions * 0.86), "pageviews": round(sessions * 2.4), "pages_per_session": 2.4, "bounce_rate": 44.1, "avg_session_seconds": 71}],
        "conversion_rate_agg": [{"conversion_rate": round(orders / sessions, 4), "orders": orders, "sessions": sessions}],
        "checkout": [{"checkouts_started": round(orders * 1.9), "unique_checkout_sessions": round(orders * 1.8)}],
        "top_spus": FIXTURES["top_products"],
        "sales_source": FIXTURES["sales_source"],
        "session_source": FIXTURES["session_source"],
    }[pipe]
    return {"data": data, "rows": len(data)}


def period(args):
    if "days" in args:
        return day(args["days"] - 1), day(0)
    if "date_from" not in args or "date_to" not in args:
        raise ToolError("Send the period: days, or date_from and date_to.")
    return args["date_from"], args["date_to"]


def get_analytics_view(args):
    if SCENARIO.get("limited"):
        raise ToolError(PLAN_REFUSAL)
    offsets = days_between(*period(args))
    sessions = sum(FIXTURES["sessions"][i] for i in offsets)
    view = args["view"]
    if view == "commerce-trend":
        rows = [
            {"currency": c, "date": day(i), "order_placed_revenue": v, "orders_placed": round(FIXTURES["orders"][i] * s), "order_paid_revenue": v, "orders_paid": round(FIXTURES["orders"][i] * s)}
            for i in sorted(offsets, reverse=True)
            for c, v, s in currency_rows(i)
        ]
    elif view == "overview":
        rows = [{"sessions": sessions, "visitors": round(sessions * 0.86), "pageviews": round(sessions * 2.4), "pages_per_session": 2.4, "bounce_rate": 44.1, "avg_session_seconds": 71}]
    elif view == "trend":
        rows = [{"date": day(i), "sessions": FIXTURES["sessions"][i], "visitors": round(FIXTURES["sessions"][i] * 0.86)} for i in sorted(offsets, reverse=True)]
    elif view == "cart-creation":
        rows = [{"date": day(i), "carts": FIXTURES["carts"][i]} for i in sorted(offsets, reverse=True)]
    else:
        rows = []
    return {"next_cursor": None, "row_part": None, "rows": rows, "stale": False, "view": view}


def get_product_analytics(args):
    if SCENARIO.get("limited"):
        raise ToolError(PLAN_REFUSAL)
    return {"status": "complete", "view": args["view"], "next_cursor": None, "products": FIXTURES["product_analytics"]}


def list_products(args, state):
    phrases = args.get("q", [])
    phrases = [phrases] if isinstance(phrases, str) else phrases
    found = [p for p in state["products"] if not phrases or any(q.lower() in p["title"].lower() for q in phrases)]
    answer = {"products": found, "count": len(found), "marketCurrencies": ["usd"]}
    if not found:
        answer["emptySearchHint"] = "Search a shorter name before you say a product is missing."
    return answer


def variant_count(product):
    if product.get("variants"):
        return len(product["variants"])
    count = 1
    for values in (product.get("options") or {}).values():
        count *= len(values)
    return count


def add_products(args, state):
    defaults = args.get("defaults", {})
    plans = [{**defaults, **product} for product in args["products"]]
    if len(plans) > 25:
        raise ToolError("products takes at most 25 products.")
    for index, plan in enumerate(plans):
        where = f'products[{index}] "{plan.get("title")}"'
        if len(plan.get("images", [])) > 8:
            raise ToolError(f"{where}: images takes at most 8 images.")
        if variant_count(plan) > 50:
            raise ToolError(f"{where}: more than 50 variants. Give fewer values, or split the product.")
        if plan.get("variants"):
            for variant in plan["variants"]:
                if not variant.get("title") or not variant.get("prices"):
                    raise ToolError(f"{where}: each variant needs title and prices.")
                if any("amount" not in p or "currency_code" not in p for p in variant["prices"]):
                    raise ToolError(f"{where}: each price needs amount and currency_code.")
        elif "price" not in plan:
            raise ToolError(f"{where}: give price, or give variants with their prices.")
        elif "currency_code" not in plan:
            raise ToolError(f'{where}: give currency_code, such as "usd", for price.')
    lines = []
    for index, plan in enumerate(plans):
        number = len(state["products"]) + 1
        handle = plan["title"].lower().replace(" ", "-")
        product = {"id": f"prod_{number:03d}", "handle": handle, "title": plan["title"], "status": plan.get("status", "draft"), "variant_count": variant_count(plan)}
        state["products"].append({**product, "input": plan})
        if SCENARIO.get("last_line_times_out") and not state["timed_out"] and index == len(plans) - 1:
            state["timed_out"] = True
            lines.append({"created": False, "code": "timeout", "error": "The store did not answer in time.", "state": "unknown", "title": plan["title"]})
        else:
            lines.append({"created": True, **product})
    created = sum(line["created"] for line in lines)
    result = {"success": True, "created": created, "failed": len(lines) - created, "products": lines}
    job_id = f"job_{len(state['jobs']) + 1}"
    state["jobs"][job_id] = result
    return {"status": "running", "job_id": job_id, "note": "Call get_tool_job with this job_id and the same store_id."}


def read_web(args):
    page = FIXTURES["pages"].get(args["url"])
    if page is None:
        raise ToolError("Runner could not read this page.")
    return {"url": args["url"], "markdown": page}


def answer(name, args, state):
    check_arguments(name, args)
    if name == "list_stores":
        return {"stores": SCENARIO["stores"], "next_cursor": None}
    if name == "get_store_settings":
        store = next(s for s in SCENARIO["stores"] if s["store_id"] == args["store_id"])
        return {"name": store["name"], "isDraft": False, "contactEmail": "hello@example.com"}
    if name == "get_tool_job":
        if args["job_id"] not in state["jobs"]:
            raise ToolError("Runner has no job with this job_id for this store and connection.")
        return state["jobs"][args["job_id"]]
    if name == "list_products":
        return list_products(args, state)
    if name == "get_product":
        found = [p for p in state["products"] if p["id"] == args["id"]]
        if not found:
            raise ToolError("Product not found.")
        return found[0]
    if name == "add_products":
        return add_products(args, state)
    if name == "update_product":
        for product in state["products"]:
            if product["id"] == args["id"]:
                product.update({k: v for k, v in args.items() if k in ("title", "status", "description")})
                return product
        raise ToolError("Product not found.")
    return {"read_web": read_web, "get_report": get_report, "get_analytics_view": get_analytics_view, "get_product_analytics": get_product_analytics}[name](args)


def call_tool(params):
    state = load_state()
    name, args = params["name"], params.get("arguments") or {}
    try:
        body, failed = {"result": answer(name, args, state)}, False
    except ToolError as error:
        body, failed = {"error": str(error)}, True
    state["calls"].append({"tool": name, "arguments": args, "failed": failed})
    STATE_PATH.write_text(json.dumps(state, indent=1))
    return {"content": [{"type": "text", "text": json.dumps(body)}], "isError": failed}


def handle(method, params):
    if method == "initialize":
        return {"protocolVersion": params["protocolVersion"], "capabilities": {"tools": {}}, "serverInfo": {"name": "runner", "version": "mock"}, "instructions": FIXTURES["instructions"]}
    if method == "tools/list":
        return {"tools": TOOLS}
    if method == "tools/call":
        return call_tool(params)
    return {}


for line in sys.stdin:
    message = json.loads(line)
    if "id" in message:
        print(json.dumps({"jsonrpc": "2.0", "id": message["id"], "result": handle(message["method"], message.get("params", {}))}), flush=True)

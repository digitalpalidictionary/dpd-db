# -*- coding: utf-8 -*-
from contextlib import contextmanager
from typing import Annotated

import anyio
import uvicorn
from fastapi import FastAPI, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import (
    HTMLResponse,
    JSONResponse,
    PlainTextResponse,
    RedirectResponse,
    Response,
)
from exporter.webapp.precompressed_index import IndexStaticFiles, digest
from fastapi.templating import Jinja2Templates
from sqlalchemy.exc import OperationalError
from starlette.convertors import Convertor, register_url_convertor
from sqlalchemy.orm import sessionmaker
import re

from db.db_helpers import get_db_session
from db.models import BoldDefinition, DbInfo
from audio.db.db_helpers import get_audio_record
from exporter.webapp.db_query import (
    COLUMNS,
    DEFAULT_COLUMNS,
    MAX_FILTERS,
    MAX_LIMIT,
    QueryError,
    check_columns,
    clamp_limit,
    make_filters,
    run_query,
)
from exporter.webapp.lazy_panels import split_hidden_panels
from exporter.webapp.response_encoding import encode_search_response
from exporter.webapp.preloads import (
    make_ascii_to_unicode_dict,
    make_headwords_clean_set,
    make_roots_count_dict,
)
from exporter.webapp.site_facts import JSON_LD, LLMS_TXT, SITE_FACTS
from exporter.webapp.toolkit import (
    LICENSE_LINK_HEADER,
    LICENSE_NOTICE,
    make_dpd_html,
)
from tools.css_manager import CSSManager
from tools.paths import ProjectPaths
from tools.pali_text_files import cst_texts
from tools.search_deadline import (
    BUSY_MESSAGE,
    SearchStopped,
    install_regexp,
    regex_deadline,
    sub,
)
from tools.tipitaka_db import search_all_cst_texts, search_books
from tools.configger import config_test
from tools.translit import auto_translit_to_roman
from prometheus_fastapi_instrumentator import Instrumentator

pth: ProjectPaths = ProjectPaths()
app = FastAPI()

# Link is not a CORS-safelisted response header, so without expose_headers the
# licence notice is unreadable to cross-origin browser clients.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    expose_headers=["Link"],
)
app.add_middleware(GZipMiddleware, minimum_size=500)
static_files = IndexStaticFiles(directory=str(pth.webapp_static_dir))
app.mount("/static", static_files, name="static")

# Create session factory for database connections
SessionLocal = sessionmaker(
    autocommit=False, autoflush=False, bind=get_db_session(pth.dpd_db_path).bind
)


@contextmanager
def get_db():
    """Provide a transactional scope around a series of operations."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Preload data that is shared across languages
with get_db() as db_session:
    roots_count_dict = make_roots_count_dict(db_session)
    headwords_clean_set = make_headwords_clean_set(db_session)
    ascii_to_unicode_dict = make_ascii_to_unicode_dict(db_session)
    bd_count = db_session.query(BoldDefinition).count()

    # Fetch database version for search index cache-busting
    db_info = (
        db_session.query(DbInfo).filter(DbInfo.key == "dpd_release_version").first()
    )
    dpd_release_version = db_info.value if db_info else "unknown"

# Set up templates
templates = Jinja2Templates(directory=str(pth.webapp_templates_dir))

# Update CSS
css_manager = CSSManager()
css_manager.update_webapp_css()

# pyrefly: ignore  # jinja2 leaves Environment.globals unannotated, so its value
# type infers as the union of jinja's own defaults; extending it is the
# documented usage.
templates.env.globals.update(
    {
        "show_tbw": config_test("dictionary", "show_tbw", "yes"),
        # Every script and style home.html loads shares one version, computed
        # at startup. Once the server restarts after a change, new pages get
        # fresh URLs for all of them. The server only has the current files,
        # so an old cached page, or one rendered while files are replaced
        # before a restart, can still mix old and new. dpd.css is written
        # above, so its new content is included.
        "webapp_asset_version": digest(
            b"\0".join(
                (pth.webapp_static_dir / name).read_bytes()
                for name in (
                    "dpd.css",
                    "home.css",
                    "switch.css",
                    "tt.css",
                    "db_query.css",
                    "app.js",
                    "home.js",
                    "bold_definitions.js",
                    "tipitaka_translations.js",
                    "db_query.js",
                    "dpd.js",
                    "sorter.js",
                )
            )
        ),
    }
)
# URLs with this version are cached for a year without revalidating (#285).
static_files.asset_version = str(templates.env.globals["webapp_asset_version"])

# The Database Query tab lists every DpdHeadword field
dq_globals = {
    "dq_columns": COLUMNS,
    "dq_default_columns": DEFAULT_COLUMNS,
    "dq_max_limit": MAX_LIMIT,
    "dq_max_filters": MAX_FILTERS,
}
# pyrefly: ignore  # Environment.globals is unannotated, as in the update above
templates.env.globals.update(dq_globals)
# A separate call from the first update: test_asset_version.py executes that
# one with a limited namespace.
# pyrefly: ignore  # Environment.globals is unannotated, as in the update above
templates.env.globals.update({"site": SITE_FACTS, "site_json_ld": JSON_LD})

# Global CSS and JS
with open(pth.webapp_css_path, encoding="utf-8") as f:
    dpd_css = f.read()

with open(pth.webapp_js_path, encoding="utf-8") as f:
    dpd_js = f.read()

with open(pth.webapp_home_simple_css_path, encoding="utf-8") as f:
    home_simple_css = f.read()


# FIXME
history_list: list[tuple[str, str, str]] = []


@app.get("/")
def home_page(request: Request, response_class=HTMLResponse):
    """Home page."""

    return templates.TemplateResponse(
        request,
        "home.html",
        {
            "dpd_results": "",
            "bd_count": bd_count,
            "book_options": list(cst_texts.keys()),
            "dpd_release_version": dpd_release_version,
            # Only the bare front page is the canonical address; /?q=word and
            # /?tab=bd are other views, and any query string (tracking too)
            # must not claim to be the front page.
            "canonical_url": SITE_FACTS["url"] if not request.query_params else None,
        },
    )


@app.get("/bd")
def bold_definitions_page(request: Request, response_class=HTMLResponse):
    """Bold definitions landing page"""

    return templates.TemplateResponse(
        request,
        "home.html",
        {
            "dpd_results": "",
            "bd_count": bd_count,
            "book_options": list(cst_texts.keys()),
            "dpd_release_version": dpd_release_version,
        },
    )


@app.get("/search_html", response_class=HTMLResponse)
def db_search_html(request: Request, q: str):
    """Returns a JSON with HTML."""

    q_roman = auto_translit_to_roman(q)

    dpd_html, summary_html = make_dpd_html(
        q_roman,
        pth,
        templates,
        roots_count_dict,
        headwords_clean_set,
        ascii_to_unicode_dict,
        fold_variants=True,
    )
    return templates.TemplateResponse(
        request,
        "home.html",
        {
            "q": q,
            "dpd_results": dpd_html,
            "book_options": list(cst_texts.keys()),
        },
        headers=LICENSE_LINK_HEADER,
    )


@app.get("/search_json", response_class=JSONResponse)
def db_search_json(request: Request, q: str, lazy: bool = False, fold: bool = False):
    """Main search route for website.

    With lazy=1, hidden panels are sent empty and their contents arrive in
    "panels", for the browser to build when each is opened.
    With fold=1, a long variants table shows its first rows and a button."""

    q_roman = auto_translit_to_roman(q)

    dpd_html, summary_html = make_dpd_html(
        q_roman,
        pth,
        templates,
        roots_count_dict,
        headwords_clean_set,
        ascii_to_unicode_dict,
        fold_variants=fold,
    )
    response_data = {
        "summary_html": summary_html,
        "dpd_html": dpd_html,
        "license": LICENSE_NOTICE,
    }
    if lazy:
        response_data["dpd_html"], response_data["panels"] = split_hidden_panels(
            dpd_html
        )
    return encode_search_response(
        request, JSONResponse(content=response_data, headers=LICENSE_LINK_HEADER)
    )


@app.get("/gd", response_class=HTMLResponse)
def db_search_gd(request: Request, search: str):
    """Returns pure HTML for GoldenDict and MDict."""

    search_roman = auto_translit_to_roman(search)

    dpd_html, summary_html = make_dpd_html(
        search_roman,
        pth,
        templates,
        roots_count_dict,
        headwords_clean_set,
        ascii_to_unicode_dict,
        fold_variants=True,
    )
    global dpd_css, dpd_js, home_simple_css

    return templates.TemplateResponse(
        request,
        "home_simple.html",
        {
            "search": search,
            "dpd_results": dpd_html,
            "summary": summary_html,
            "dpd_css": dpd_css,
            "dpd_js": dpd_js,
            "home_simple_css": home_simple_css,
        },
        headers=LICENSE_LINK_HEADER,
    )


BD_DISPLAY_LIMIT = 100


@app.get("/bd_search", response_class=HTMLResponse)
def db_search_bd(
    request: Request,
    q1: str,
    q2: str,
    option: str,
):
    """Search route for bold definitions."""

    from tools.bold_definitions_search import BoldDefinitionsSearchManager

    bd_searcher = BoldDefinitionsSearchManager()

    too_many_results = False
    with regex_deadline() as deadline:
        try:
            # one row past the display limit tells us there are more
            results = bd_searcher.search(q1, q2, option, limit=BD_DISPLAY_LIMIT + 1)
            too_many_results = len(results) > BD_DISPLAY_LIMIT
            results = results[:BD_DISPLAY_LIMIT]

            if results:
                count = f"{BD_DISPLAY_LIMIT}+" if too_many_results else len(results)
                message = f"<b>{count}</b> results found"
            else:
                message = "<b>0</b> results found - broaden your search or try the fuzzy option"

            # highlight search_2
            if q2:
                # only the plain option treats q2 as text, not as a pattern
                highlight = re.escape(q2) if option == "plain" else q2
                for result in results:
                    result.commentary = sub(
                        f"({highlight}?)",  # Add ? to make quantifiers non-greedy
                        r"<span class='hi'>\g<1></span>",
                        result.commentary,
                    )
        except (SearchStopped, OperationalError):
            # SQLite wraps an error raised inside REGEXP, so ask the deadline
            if deadline.stopped is None:
                raise
            results = []
            too_many_results = False
            message = deadline.stopped.message

    history_list = update_history(q1, q2, option)

    return templates.TemplateResponse(
        request,
        "bold_definitions.html",
        {
            "results": results,
            "search_1": q1,
            "search_2": q2,
            "search_option": option,
            "message": message,
            "too_many_results": too_many_results,
            "history": history_list,
        },
    )


@app.get("/tt_search", response_class=JSONResponse)
def tt_search(request: Request, q: str, book: str, lang: str):
    """Search Tipiṭaka Translations."""

    # Limit results
    limit = 100

    q = q.strip()
    if not q:
        return JSONResponse(content={"total": 0, "results": []})

    # Parse books (comma-separated list), each searched once
    books = list(dict.fromkeys(b.strip() for b in book.split(",") if b.strip()))

    # Determine search column
    search_column = "pali_text" if lang == "Pāḷi" else "english_translation"

    # Perform search. One row past the limit tells us there are more.
    try:
        with regex_deadline():
            if "all" in books:
                results = search_all_cst_texts(
                    q, search_column=search_column, limit=limit + 1
                )
            else:
                results = search_books(
                    books, q, search_column=search_column, limit=limit + 1
                )
    except SearchStopped as stopped:
        return JSONResponse(
            content={"total": 0, "results": [], "error": stopped.message}
        )

    total_count = len(results)
    results = results[:limit]

    # Generate JSON
    response_data = {"total": total_count, "results": []}

    if results:
        for i, (pali_text, eng_trans, table_name, book_name) in enumerate(results, 1):
            response_data["results"].append(
                {
                    "id": i,
                    "pali": pali_text,
                    "eng": eng_trans,
                    "book": book_name,
                    "table": table_name,
                }
            )

    return JSONResponse(content=response_data)


@app.get("/dq_search", response_class=JSONResponse)
def dq_search(
    field: Annotated[list[str] | None, Query()] = None,
    search: Annotated[list[str] | None, Query()] = None,
    value: Annotated[list[str] | None, Query()] = None,
    logic: Annotated[list[str] | None, Query()] = None,
    columns: str = "",
    limit: int = MAX_LIMIT,
):
    """Database Query tab: headwords whose columns match the filters.

    Filter i is field[i], search[i], value[i] and logic[i], where logic joins
    it to the filter before it and "or" starts a new group of filters."""

    try:
        filters = make_filters(field or [], search or [], value or [], logic or [])
        shown = check_columns([column for column in columns.split(",") if column])
    except QueryError as error:
        return JSONResponse(
            content={"columns": [], "rows": [], "more": False, "error": str(error)},
            status_code=400,
        )

    with regex_deadline() as deadline, get_db() as db_session:
        install_regexp(db_session)
        try:
            rows, more = run_query(db_session, filters, shown, clamp_limit(limit))
        except (SearchStopped, OperationalError):
            # SQLite wraps an error raised inside REGEXP, so ask the deadline
            if deadline.stopped is None:
                raise
            return JSONResponse(
                content={
                    "columns": shown,
                    "rows": [],
                    "more": False,
                    "error": deadline.stopped.message,
                }
            )

    return JSONResponse(
        content={
            "columns": shown,
            "rows": rows,
            "more": more,
            "license": LICENSE_NOTICE,
        },
        headers=LICENSE_LINK_HEADER,
    )


@app.get("/audio/{headword}", response_class=Response)
def get_audio(request: Request, headword: str, gender: str = "male"):
    """Serve audio file for a headword with byte-range support."""

    cleaned_headword = re.sub(r" \d.*$", "", headword)
    audio_data = get_audio_record(cleaned_headword, gender)

    if audio_data:
        file_size = len(audio_data)
        range_header = request.headers.get("range")

        headers = {
            "Accept-Ranges": "bytes",
        }

        if range_header:
            match = re.match(r"bytes=(\d{1,15})-(\d{0,15})", range_header)
            if match:
                start = int(match.group(1))
                end = int(match.group(2)) if match.group(2) else file_size - 1

                if start < file_size:
                    chunk = audio_data[start : end + 1]
                    headers["Content-Range"] = f"bytes {start}-{end}/{file_size}"
                    headers["Content-Length"] = str(len(chunk))
                    return Response(
                        content=chunk,
                        status_code=206,
                        headers=headers,
                        media_type="audio/mpeg",
                    )

        headers["Content-Length"] = str(file_size)
        return Response(
            content=audio_data,
            status_code=200,
            headers=headers,
            media_type="audio/mpeg",
        )

    return Response(status_code=404)


def update_history(
    search_1: str, search_2: str, option: str
) -> list[tuple[str, str, str]]:
    global history_list
    history_tuple = (search_1, search_2, option)
    if history_tuple in history_list:
        history_list.remove(history_tuple)
    history_list.insert(0, history_tuple)
    history_list = history_list[:250]
    return history_list


# Global metrics for /status
metrics = {
    "total_requests": 0,
    "active_requests": 0,
    "total_time": 0.0,
    "ema_time": 0.0,  # Exponential Moving Average for recent performance
    "official": {},  # route_pattern -> {"count": 0, "history": [], "avg_time": 0, "max_time": 0}
    "other": {"count": 0, "history": []},
}


# Dictionary lookups take turns. Measured on the live app: 8 lookups took 6.7 s
# one at a time, 7.6 s two at a time, 12.3 s four at a time and 16.7 s all at
# once, and 40 at once held the whole server for 115 s, because the page
# rendering threads fight over Python's global lock. Waiting costs a request
# no thread. Two heavy lookups finish together in about 1.9 s, so a 20 s wait
# drains about 20 of them: a longer line would only make visitors wait the
# full 20 s and then be told "busy" anyway.
LOOKUP_PATHS = {"/search_json", "/search_html", "/gd"}
LOOKUP_RUNNING = 2
LOOKUP_MAX_WAITING = 20
LOOKUP_WAIT_SECONDS = 20.0
lookup_limiter = anyio.CapacityLimiter(LOOKUP_RUNNING)


def lookup_busy_response(path: str) -> Response:
    page = f'<p class="dpd">{BUSY_MESSAGE}</p>'
    # This middleware sits outside the CORS middleware, so a busy answer skips
    # it. A page on another site would get a CORS error instead of the message
    # unless the answer carries those headers and the licence link itself.
    headers = {
        "Retry-After": "10",
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Expose-Headers": "Link",
        **LICENSE_LINK_HEADER,
    }
    if path == "/search_json":
        # same shape as a normal answer: the page shows dpd_html whatever the status
        return JSONResponse(
            {"summary_html": "", "dpd_html": page, "license": LICENSE_NOTICE},
            status_code=503,
            headers=headers,
        )
    return HTMLResponse(page, status_code=503, headers=headers)


@app.middleware("http")
async def lookups_take_turns(request: Request, call_next):
    path = request.url.path
    # GET only: a browser's CORS preflight (OPTIONS) must not wait in the line
    if path not in LOOKUP_PATHS or request.method != "GET":
        return await call_next(request)
    if (
        lookup_limiter.available_tokens == 0
        and lookup_limiter.statistics().tasks_waiting >= LOOKUP_MAX_WAITING
    ):
        return lookup_busy_response(path)
    try:
        with anyio.fail_after(LOOKUP_WAIT_SECONDS):
            await lookup_limiter.acquire()
    except TimeoutError:
        return lookup_busy_response(path)
    try:
        return await call_next(request)
    finally:
        lookup_limiter.release()


@app.middleware("http")
async def track_performance(request: Request, call_next):
    # Ignore background noise
    path = request.url.path
    if (
        path.startswith("/static")
        or path == "/favicon.ico"
        or path == "/metrics"
        or path == "/status"
    ):
        return await call_next(request)

    import time
    from urllib.parse import unquote
    from starlette.routing import Match

    start_time = time.time()
    metrics["active_requests"] += 1
    metrics["total_requests"] += 1

    try:
        response = await call_next(request)
        return response
    finally:
        process_time = (time.time() - start_time) * 1000  # Convert to ms
        metrics["total_time"] += process_time / 1000
        metrics["active_requests"] -= 1

        # Update Exponential Moving Average (alpha=0.1)
        if metrics["ema_time"] == 0:
            metrics["ema_time"] = process_time
        else:
            metrics["ema_time"] = (process_time * 0.1) + (metrics["ema_time"] * 0.9)

        # Resolve the route pattern
        route_pattern = None
        # Try to get the route from the scope first (FastAPI/Starlette set this after routing)
        route_obj = request.scope.get("route")
        if route_obj:
            route_pattern = getattr(route_obj, "path", None)

        if not route_pattern:
            for route in request.app.router.routes:
                match, _ = route.matches(request.scope)
                if match == Match.FULL:
                    route_pattern = getattr(route, "path", None)
                    break

        # Decode Unicode request string
        request_display = unquote(str(request.url.path))
        if request.url.query:
            request_display += f"?{unquote(str(request.url.query))}"

        if route_pattern:
            # Official Endpoint
            if route_pattern not in metrics["official"]:
                metrics["official"][route_pattern] = {
                    "count": 0,
                    "history": [],
                    "avg_time": 0.0,
                    "max_time": 0.0,
                }

            m = metrics["official"][route_pattern]
            m["count"] += 1
            # Update endpoint average and max
            m["avg_time"] = (
                (process_time * 0.1) + (m["avg_time"] * 0.9)
                if m["avg_time"] > 0
                else process_time
            )
            if process_time > m["max_time"]:
                m["max_time"] = process_time

            history = m["history"]
            if request_display not in history:
                history.insert(0, request_display)
                m["history"] = history[:10]
        else:
            # Other / Spam
            metrics["other"]["count"] += 1
            history = metrics["other"]["history"]
            if request_display not in history:
                history.insert(0, request_display)
                metrics["other"]["history"] = history[:10]


@app.get("/status", response_class=HTMLResponse)
def status_page(request: Request):
    """Human-readable status dashboard."""
    import psutil
    import platform
    import os
    from datetime import datetime
    from tools.cache_load import load_audio_dict

    process = psutil.Process()
    mem_info = process.memory_info()
    sys_mem = psutil.virtual_memory()

    # Memory Calculation (App)
    app_used = mem_info.rss
    app_total = 4096 * 1024 * 1024  # 4GB Limit
    app_percent = (app_used / app_total) * 100

    # Memory Calculation (System)
    sys_used = sys_mem.used
    sys_total = sys_mem.total
    sys_percent = sys_mem.percent

    health_color = "green"
    if app_percent > 70 or metrics["ema_time"] > 300:
        health_color = "orange"
    if app_percent > 90 or metrics["ema_time"] > 600:
        health_color = "red"

    stats = {
        "pid": os.getpid(),
        "python_version": platform.python_version(),
        "start_time": datetime.fromtimestamp(process.create_time()).strftime(
            "%Y-%m-%d %H:%M:%S"
        ),
        "uptime": str(
            datetime.now() - datetime.fromtimestamp(process.create_time())
        ).split(".")[0],
        # App Mem
        "app_mem_used": f"{app_used / 1024 / 1024:.2f} MB",
        "app_mem_total": f"{app_total / 1024 / 1024 / 1024:.2f} GB",
        "app_mem_percent": f"{app_percent:.1f}%",
        # Sys Mem
        "sys_mem_used": f"{sys_used / 1024 / 1024 / 1024:.2f} GB",
        "sys_mem_total": f"{sys_total / 1024 / 1024 / 1024:.2f} GB",
        "sys_mem_percent": f"{sys_percent:.1f}%",
        "health_color": health_color,
        "cpu_percent": f"{process.cpu_percent(interval=0.1)}%",
        "threads": process.num_threads(),
        # Performance
        "active_requests": metrics["active_requests"],
        "total_requests": metrics["total_requests"],
        "ema_response_time": f"{metrics['ema_time']:.2f} ms",
        "official": metrics["official"],
        "other": metrics["other"],
        "audio_cache_loaded": load_audio_dict.cache_info().currsize > 0,
    }

    return templates.TemplateResponse(
        request,
        "status.html",
        {
            "stats": stats,
        },
    )


class HeadwordIdConvertor(Convertor[int]):
    # 18 digits always fit SQLite's integer. Starlette's own `int` converter
    # fails with a server error on a very long digit string.
    regex = r"[0-9]{1,18}"

    def convert(self, value: str) -> int:
        return int(value)

    def to_string(self, value: int) -> str:
        return str(value)


register_url_convertor("headword_id", HeadwordIdConvertor())


ONE_DAY = {"Cache-Control": "public, max-age=86400"}
ROBOTS_TXT = "User-agent: *\nAllow: /\n"


# Neither route is in LOOKUP_PATHS, so they never wait in the lookup line.
@app.api_route("/robots.txt", methods=["GET", "HEAD"], response_class=PlainTextResponse)
def robots_txt():
    """Audits and some tools look for it; a 404 already means "fetch anything"."""

    return PlainTextResponse(ROBOTS_TXT, headers=ONE_DAY)


@app.api_route("/llms.txt", methods=["GET", "HEAD"], response_class=PlainTextResponse)
def llms_txt():
    """Facts about DPD for AI tools, from exporter/webapp/site_facts.py."""

    return PlainTextResponse(LLMS_TXT, headers=ONE_DAY)


@app.get("/{headword_id:headword_id}")
def permalink_page(headword_id: int):
    """Citation permalink, eg /24043 — redirects to the entry itself.

    The int converter only matches digits, so no named route — including ones
    registered after this one, like /metrics — can fall into it."""

    # 308, not the default 307: a citation link is permanent by definition
    return RedirectResponse(url=f"/?q={headword_id}", status_code=308)


# Proactively monitor memory and performance
Instrumentator().instrument(app).expose(app)


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        # host="0.0.0.0",
        host="127.1.1.1",
        port=8080,
        reload=True,
        reload_dirs=str(pth.webapp_static_dir.parent),
    )

# Run on local machine with reload on changes
# uv run uvicorn exporter.webapp.main:app --host 127.1.1.1 --port 8080 --reload --reload-dir exporter/webapp

# Run on local network with reload on changes
# uv run uvicorn exporter.webapp.main:app --host 0.0.0.0 --port 8080 --reload --reload-dir exporter/webapp


# TODO make help popup tooltips and a toggle to turn them off
# TODO dropdown menu when searching
# TODO include mw, cpd, dppn, cone, etc.
# TODO add set names in lookup table

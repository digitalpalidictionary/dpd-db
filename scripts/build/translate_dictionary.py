#!/usr/bin/env python3

"""Machine-translate the English parts of DPD via the `claude` CLI: headword meanings
and notes, set names, root meanings, sutta information, abbreviations and help.

Only text missing from `shared_data/translations/<lang>/dictionary.tsv` is sent, commonest
words first, so the script can be stopped and rerun at any time, and a rerun
after a data update only translates what changed. Existing lines, including hand
corrections, are never overwritten.

    uv run scripts/build/translate_dictionary.py --lang vi --limit 300
    uv run scripts/build/translate_dictionary.py --lang vi"""

import argparse
import json
import re
import shutil
import subprocess
import tempfile
import time
from concurrent.futures import Future, ThreadPoolExecutor, as_completed
from dataclasses import dataclass

from sqlalchemy.orm import Session

from db.db_helpers import get_db_session
from db.models import DpdHeadword, DpdRoot, SuttaInfo
from tools.dictionary_translator import (
    ROOT_FIELDS,
    SUTTA_FIELDS,
    available_languages,
    dictionary_path,
    format_line,
    load_language,
    load_prompt,
    load_translations,
    save_translations,
)
from tools.paths import ProjectPaths
from tools.printer import printer as pr
from tools.tsv_read_write import read_tsv_dict

MAX_PASSES = 3
MAX_FAILURES_IN_A_ROW = 5
REQUEST_TIMEOUT = 600
MAX_BATCH_CHARS = 8000
# Stands in for a line break, since each text must stay on one line
BREAK = "⏎"


@dataclass(frozen=True)
class Item:
    """One distinct English text, with context to help pick the right sense."""

    english: str
    context: str
    is_gloss: bool = True


@dataclass
class BatchResult:
    translations: dict[str, str]
    cost_usd: float
    error: str = ""


def collect_items(db_session: Session, pth: ProjectPaths) -> list[Item]:
    """Every distinct English text the exporter shows. Meanings come first, with
    the commonest headwords at the front."""
    items: dict[str, Item] = {}

    def add(english: str | None, context: str, is_gloss: bool = True) -> None:
        if english and english not in items and re.search("[A-Za-z]", english):
            items[english] = Item(english, context, is_gloss)

    headwords = (
        db_session.query(
            DpdHeadword.lemma_1,
            DpdHeadword.pos,
            DpdHeadword.meaning_1,
            DpdHeadword.meaning_2,
            DpdHeadword.meaning_lit,
            DpdHeadword.notes,
            DpdHeadword.family_set,
        )
        .order_by(DpdHeadword.ebt_count.desc(), DpdHeadword.id)
        .all()
    )
    for row in headwords:
        context = f"{re.sub(r' [0-9].*$', '', row.lemma_1)}, {row.pos}"
        add(row.meaning_1 or row.meaning_2, context)
        add(row.meaning_lit, context)
    for row in headwords:
        lemma = re.sub(r" [0-9].*$", "", row.lemma_1)
        add(row.notes, f"note on {lemma}", False)
        for set_name in row.family_set.split("; "):
            add(set_name, "name of a set of words", False)

    for root in db_session.query(DpdRoot).all():
        for field in ROOT_FIELDS:
            is_note = field == "note"
            context = f"note on root {root.root}" if is_note else f"root {root.root}"
            add(getattr(root, field), context, False)

    for sutta in db_session.query(SuttaInfo).all():
        for field in SUTTA_FIELDS:
            kind = field.split("_", 1)[1].replace("_", " ")
            add(getattr(sutta, field), f"{kind} of {sutta.dpd_sutta}", False)

    for row in read_tsv_dict(pth.abbreviations_tsv_path):
        for column in ("meaning", "explanation"):
            add(row[column], f"abbreviation {row['abbrev']}", False)
    for row in read_tsv_dict(pth.abbreviations_other_tsv_path):
        for column in ("meaning", "notes"):
            context = f"abbreviation {row['abbreviation']} in {row['source']}"
            add(row[column], context, False)
    for row in read_tsv_dict(pth.help_tsv_path):
        add(row["meaning"], f"help on {row['help']}", False)

    return list(items.values())


def make_batches(items: list[Item], batch_size: int) -> list[list[Item]]:
    """Split by count and by length, as some texts run to thousands of letters."""
    batches: list[list[Item]] = []
    chars = 0
    for item in items:
        size = len(item.english)
        if (
            not batches
            or len(batches[-1]) >= batch_size
            or chars + size > MAX_BATCH_CHARS
        ):
            batches.append([])
            chars = 0
        batches[-1].append(item)
        chars += size
    return batches


def is_valid(item: Item, translation: str) -> bool:
    """Reject empty text, echoed context, and any lost line break, html tag or
    number. In prose, small numbers may be spelled out ("Tứ niệm xứ")."""
    english = item.english
    if not translation or re.search(r"[\t⟦⟧]", translation):
        return False
    if english.count("\n") != translation.count("\n"):
        return False
    tag = r"</?[a-zA-Z][^>]*>"
    if sorted(re.findall(tag, english)) != sorted(re.findall(tag, translation)):
        return False
    # Ordinals are exempt: "1st person" is correctly "ngôi thứ nhất".
    numbers = re.findall(r"\d+(?:\.\d+)*(?!\d|st|nd|rd|th)", english)
    if not item.is_gloss:
        numbers = [n for n in numbers if "." in n or len(n) > 3]
    return all(number in translation for number in numbers)


def parse_reply(reply: str, batch: list[Item]) -> dict[str, str]:
    """Match numbered reply lines to their items, dropping anything invalid."""
    translations: dict[str, str] = {}
    for line in reply.splitlines():
        match = re.match(r"^\s*(\d+)\t(.+)$", line)
        if not match:
            continue
        index = int(match.group(1)) - 1
        if not 0 <= index < len(batch):
            continue
        item = batch[index]
        translation = re.sub(rf"\s*{BREAK}\s*", "\n", match.group(2).strip())
        if is_valid(item, translation):
            translations[item.english] = translation
    return translations


def flatten(text: str) -> str:
    return text.replace("\n", BREAK).replace("\t", " ")


def translate_batch(
    batch: list[Item], system_prompt: str, model: str, claude_path: str, work_dir: str
) -> BatchResult:
    """Send one batch. Tools, settings and project instructions are switched off,
    and it runs outside the repo, so each call carries only the prompt."""
    prompt = "\n".join(
        f"{n}\t{flatten(item.english)} ⟦{item.context}⟧"
        for n, item in enumerate(batch, start=1)
    )
    command = [
        claude_path,
        "-p",
        "--model",
        model,
        "--effort",
        "low",
        "--output-format",
        "json",
        "--system-prompt",
        system_prompt,
        "--tools",
        "",
        "--setting-sources",
        "",
        "--strict-mcp-config",
        "--disable-slash-commands",
        "--no-session-persistence",
    ]
    try:
        process = subprocess.run(
            command,
            input=prompt,
            capture_output=True,
            text=True,
            timeout=REQUEST_TIMEOUT,
            check=False,
            cwd=work_dir,
        )
    except subprocess.TimeoutExpired:
        return BatchResult({}, 0.0, "timed out")

    try:
        payload = json.loads(process.stdout)
    except json.JSONDecodeError:
        return BatchResult({}, 0.0, (process.stdout or process.stderr).strip()[:300])

    cost = float(payload.get("total_cost_usd") or 0)
    result = str(payload.get("result") or "")
    if payload.get("is_error"):
        return BatchResult({}, cost, result[:300])
    translations = parse_reply(result, batch)
    error = "" if translations else f"unusable reply: {result[:200]}"
    return BatchResult(translations, cost, error)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lang", choices=available_languages(), required=True)
    parser.add_argument("--model", default="opus")
    parser.add_argument("--limit", type=int, default=0, help="0 = everything")
    parser.add_argument("--batch-size", type=int, default=200)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--max-cost", type=float, default=200.0, help="USD, list price")
    args = parser.parse_args()

    pr.tic()
    pr.yellow_title(f"translating to {load_language(args.lang).bookname}")

    claude_path = shutil.which("claude")
    if not claude_path:
        pr.red("claude CLI not found on PATH")
        raise SystemExit(1)

    pth = ProjectPaths()
    tsv_path = dictionary_path(args.lang)
    system_prompt = load_prompt(args.lang)
    translations = load_translations(tsv_path)
    db_session = get_db_session(pth.dpd_db_path)
    items = collect_items(db_session, pth)
    db_session.close()

    todo = [item for item in items if item.english not in translations]
    pr.summary("distinct texts", len(items))
    pr.summary("still to translate", len(todo))
    if args.limit:
        todo = todo[: args.limit]

    # Rewrite first: guarantees the file exists and ends in a newline before
    # results are appended to it.
    save_translations(tsv_path, translations)

    start = time.monotonic()
    total = len(todo)
    done = 0
    cost = 0.0
    failures_in_a_row = 0
    stop_reason = ""

    with (
        tempfile.TemporaryDirectory() as work_dir,
        tsv_path.open("a", encoding="utf-8") as file,
    ):

        def record(result: BatchResult) -> None:
            nonlocal cost, done
            cost += result.cost_usd
            done += len(result.translations)
            translations.update(result.translations)
            for english, translation in result.translations.items():
                file.write(format_line(english, translation))
            file.flush()

        for _ in range(MAX_PASSES):
            todo = [item for item in todo if item.english not in translations]
            if not todo or stop_reason:
                break
            batches = make_batches(todo, args.batch_size)
            with ThreadPoolExecutor(max_workers=args.workers) as pool:
                futures = [
                    pool.submit(
                        translate_batch,
                        batch,
                        system_prompt,
                        args.model,
                        claude_path,
                        work_dir,
                    )
                    for batch in batches
                ]
                recorded: set[Future[BatchResult]] = set()
                for future in as_completed(futures):
                    recorded.add(future)
                    result = future.result()
                    record(result)

                    if result.error:
                        failures_in_a_row += 1
                        pr.red(f"batch failed: {result.error}")
                    else:
                        failures_in_a_row = 0
                        minutes = (time.monotonic() - start) / 60
                        pr.white(f"{done}/{total}  {minutes:.1f} min  ${cost:.3f}")

                    if failures_in_a_row >= MAX_FAILURES_IN_A_ROW:
                        stop_reason = f"{failures_in_a_row} failures in a row"
                    elif cost >= args.max_cost:
                        stop_reason = f"reached --max-cost ${args.max_cost}"
                    if stop_reason:
                        # as_completed never yields futures cancelled this way, so
                        # carrying on would wait forever. Leave the loop, but keep
                        # the batches that were already finished or under way.
                        pool.shutdown(wait=True, cancel_futures=True)
                        for other in futures:
                            if other not in recorded and not other.cancelled():
                                record(other.result())
                        break

    save_translations(tsv_path, translations)
    pr.summary("translated", done)
    pr.summary("not translated", total - done)
    pr.summary("cost usd (list price)", f"{cost:.3f}")
    pr.toc()
    if stop_reason:
        pr.red(f"stopped early: {stop_reason}. Rerun to continue.")
        raise SystemExit(1)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Automated Pre-Flight Storyboard & Flow Workflow Linter (codex-webtoon-production v2.8).

Inspects generated Google Flow workflow JSONs (`wf_epNN_*.json`) OR Python workflow builder
scripts (`build_epNN_wfs.py`, read-only without executing `main()`) and flags spatial,
character-anchoring, vehicle-geometry, camera-override, blank-strip, and safety-filter
issues BEFORE wasting Flow generation credits.

Usage:
    python scripts/preflight_storyboard.py "D:/VideoImageAI/dao-tinh-styleD/wf_ep25_*.json"
    python scripts/preflight_storyboard.py D:/VideoImageAI/dao-tinh-styleD --glob "wf_ep2[5-9]_*.json,wf_ep30_*.json"
    python scripts/preflight_storyboard.py projects/dao-tinh/scripts/build_ep25_wfs.py --strict
"""
from __future__ import annotations

import argparse
import glob
import importlib.util
import json
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


# ---------------------------------------------------------------------------
# Rule Patterns & Dictionaries
# ---------------------------------------------------------------------------

# Negated lookbehind prevents false positives on "zero speech bubbles", "no split panels", etc.
FORBIDDEN_BLANK_STRIP_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("dialogue balloon", re.compile(r"(?<!no\s)(?<!zero\s)\bdialogue\s+balloons?\b", re.I)),
    ("speech bubble space", re.compile(r"\bspeech\s+bubble\s+space\b", re.I)),
    ("leave space for dialogue/text", re.compile(r"\b(?:leave|reserve)\s+(?:clean\s+|empty\s+|blank\s+)?(?:space|margin|strip)\s+for\s+(?:dialogue|text|speech|captions?|bubbles?)\b", re.I)),
    ("blank white strip", re.compile(r"\bblank\s+(?:white\s+)?strip\b", re.I)),
    ("multi-panel strip request", re.compile(r"(?<!no\s)(?<!not\s)(?<!zero\s)\b(?:4-panel|four-panel|multi-panel|split\s+panel)\b", re.I)),
]

SAFETY_ERROR_WORDS: list[str] = [
    "naked", "nude", "nudity", "topless", "shirtless", "unclothed", "undressed",
    "strangle", "strangling", "strangled", "choke", "choking", "choked",
    "gore", "gory", "corpse", "cadaver", "dead body", "dismember", "behead",
    "terrorist", "terrorism", "sexual", "erotic", "rape", "suicide",
]

SAFETY_WARN_WORDS: list[str] = [
    "opium", "cocaine", "heroin", "narcotic", "narcotics", "meth",
    "bleeding", "bloodied", "bloodshed", "sensual", "lingerie", "underwear",
    "bare chest", "bare skin", "undress",
]

SAFETY_ERROR_RES = [(w, re.compile(rf"\b{re.escape(w)}\b", re.I)) for w in SAFETY_ERROR_WORDS]
SAFETY_WARN_RES = [(w, re.compile(rf"\b{re.escape(w)}\b", re.I)) for w in SAFETY_WARN_WORDS]

VEHICLE_LOC_RE = re.compile(r"loc[-_](?:cadillac|car|sedan|suv|van|truck|limo|cab|taxi|vehicle).*interior", re.I)
VEHICLE_IN_TEXT_RE = re.compile(r"\b(?:steering\s+wheel|dashboard|rearview\s+mirror|driver'?s\s+seat|front\s+passenger\s+seat|car\s+cabin|cadillac\s+(?:rear|front|sedan)?\s*cabin)\b", re.I)

LHD_LOCK_RE = re.compile(
    r"\b(?:LHD|left-hand-drive|left-hand\s+drive|left\s+hand\s+drive|front-left\s+(?:driver|steering)|steering\s+wheel\s+on\s+the\s+(?:front-)?left)\b",
    re.I,
)
SINGLE_WHEEL_LOCK_RE = re.compile(
    r"\b(?:(?:only\s+)?(?:one|1|single)\s+steering\s+wheel|strictly\s+one\s+steering\s+wheel|zero\s+duplicate\s+steering)\b",
    re.I,
)
FORWARD_FACING_LOCK_RE = re.compile(
    r"\b(?:forward-facing|facing\s+forward|all\s+occupants\s+facing\s+forward|seated\s+facing\s+forward)\b",
    re.I,
)

TIGHT_OR_SHIFTED_SHOT_RE = re.compile(
    r"\b(?:extreme\s+close-?up|close-?up|macro\s+close-?up|ECU|over-the-shoulder|OTS|reverse[- ]angle|rearview[- ]mirror\s+POV|low-angle\s+POV|portrait\s+close-?up|two-shot\s+close-?up|close\s+two-shot)\b",
    re.I,
)
CAMERA_OVERRIDE_RE = re.compile(
    r"(?:CAMERA\s+ANGLE\s+OVERRIDE|DO\s+NOT\s+(?:reuse|copy)\s+the\s+(?:empty\s+)?wide\s+angle|move\s+camera\s+to|reposition(?:ed)?\s+camera\s+to|override\s+(?:wide\s+)?camera\s+angle)",
    re.I,
)

INTERIOR_HALL_RE = re.compile(r"\b(?:indoor\s+hallway|interior\s+corridor|inside\s+the\s+hallway|inside\s+the\s+corridor|hotel\s+hallway|office\s+corridor)\b", re.I)
SUMMIT_CROWD_RE = re.compile(r"\b(?:conference\s+hall|summit\s+hall|banquet\s+hall|meeting\s+hall|loc[-_].*conf)\b", re.I)
POPULATED_CROWD_RE = re.compile(r"\b(?:seated\s+(?:bosses|guests|executives|delegates|attendees|crowd)|crowded|filled\s+with\s+(?:people|guests|bosses|men|bodyguards)|populated)\b", re.I)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _strip_accents(text: str) -> str:
    nfd = unicodedata.normalize("NFD", text)
    # Also normalize Vietnamese Đ/đ which does not decompose in NFD
    cleaned = "".join(ch for ch in nfd if unicodedata.category(ch) != "Mn")
    return cleaned.replace("đ", "d").replace("Đ", "D")


def _is_location_ref(ref_id: str, ref_name: str, ref_path: str = "") -> bool:
    for s in (ref_id, ref_name, Path(ref_path).name if ref_path else ""):
        low = s.lower()
        if low.startswith("loc-") or low.startswith("loc_") or low.startswith("ref_loc_") or "loc-" in low:
            return True
    return False


def _character_aliases(ref_id: str, ref_name: str, ref_path: str = "") -> list[str]:
    """Derive match tokens (exact ref filename + normalized character name) from ref metadata."""
    aliases: set[str] = set()
    if ref_name:
        aliases.add(ref_name.lower())
        aliases.add(Path(ref_name).stem.lower())
    if ref_path:
        aliases.add(Path(ref_path).name.lower())

    # Normalize id/slug into probable character name phrase
    base = ref_id.lower()
    if not base and ref_name:
        base = Path(ref_name).stem.lower()
    base = re.sub(r"^(?:ref[_-]|char[_-])", "", base)
    # Strip wardrobe/variant suffixes to keep core character name
    core = re.sub(
        r"[_-](?:casual|formal|combat|tactical|gown|suit|lounge|night|pajama|dress|uniform|injured|young|old|v\d+)$",
        "",
        base,
    )
    name_phrase = re.sub(r"[_-]+", " ", core).strip()
    if len(name_phrase) >= 3:
        aliases.add(name_phrase)
    # Also add full un-stripped phrase
    full_phrase = re.sub(r"[_-]+", " ", base).strip()
    if len(full_phrase) >= 3:
        aliases.add(full_phrase)
    return sorted(aliases)


def _prompt_mentions_ref(prompt: str, ref_id: str, ref_name: str, ref_path: str = "") -> tuple[bool, bool]:
    """Return (mentions_ref_filename, mentions_character_identity)."""
    low = prompt.lower()
    ascii_low = _strip_accents(low)

    has_filename = False
    for cand in (ref_name, Path(ref_path).name if ref_path else ""):
        if cand and cand.lower() in low:
            has_filename = True
            break

    has_identity = False
    for alias in _character_aliases(ref_id, ref_name, ref_path):
        if alias in low or alias in ascii_low:
            has_identity = True
            break

    return has_filename, has_identity


# ---------------------------------------------------------------------------
# Data Models
# ---------------------------------------------------------------------------

@dataclass
class Issue:
    severity: str  # "ERROR" | "WARN"
    code: str
    source: str
    prompt_idx: int | None  # 1-based within batch, or None for batch-level
    message: str


@dataclass
class BatchRecord:
    source: str
    label: str
    refs: list[tuple[str, str, str]]  # (id, name, local_path_or_empty)
    prompts: list[str]
    panel_hint: str = ""


@dataclass
class LintReport:
    batches_checked: int = 0
    prompts_checked: int = 0
    issues: list[Issue] = field(default_factory=list)

    @property
    def errors(self) -> list[Issue]:
        return [i for i in self.issues if i.severity == "ERROR"]

    @property
    def warnings(self) -> list[Issue]:
        return [i for i in self.issues if i.severity == "WARN"]


# ---------------------------------------------------------------------------
# Loaders (Flow JSON + Python build_epNN_wfs.py)
# ---------------------------------------------------------------------------

def load_flow_json(path: Path) -> BatchRecord:
    data = json.loads(path.read_text(encoding="utf-8"))
    nodes = data.get("workflow", {}).get("nodes", [])
    refs: list[tuple[str, str, str]] = []
    prompts: list[str] = []

    for node in nodes:
        ntype = node.get("type")
        ndata = node.get("data", {})
        if ntype == "image":
            for im in ndata.get("images", []):
                refs.append((str(im.get("id", "")), str(im.get("name", "")), ""))
        elif ntype == "prompt":
            raw_text = str(ndata.get("text", "")).strip()
            if raw_text:
                prompts.extend([p.strip() for p in raw_text.split("\n\n") if p.strip()])

    return BatchRecord(
        source=path.name,
        label=str(data.get("name", path.name)),
        refs=refs,
        prompts=prompts,
    )


def load_python_builder(path: Path) -> list[BatchRecord]:
    """Import a `build_epNN_wfs.py` read-only (`__name__ != '__main__'`) and extract `BATCHES`."""
    spec = importlib.util.spec_from_file_location(f"_preflight_{path.stem}", str(path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load python module: {path}")
    mod = importlib.util.module_from_spec(spec)
    # Ensure script directory is importable for sibling `make_flow_wf.py`
    parent_dir = str(path.resolve().parent)
    added_sys = False
    if parent_dir not in sys.path:
        sys.path.insert(0, parent_dir)
        added_sys = True
    try:
        spec.loader.exec_module(mod)
    finally:
        if added_sys and parent_dir in sys.path:
            sys.path.remove(parent_dir)

    raw_batches = getattr(mod, "BATCHES", None)
    if not raw_batches:
        return []

    records: list[BatchRecord] = []
    for item in raw_batches:
        if isinstance(item, dict):
            fname = str(item.get("filename", path.name))
            label = str(item.get("label", fname))
            panel_hint = str(item.get("panel_indices", ""))
            prompts = list(item.get("prompts", []))
            raw_refs = list(item.get("refs", []))
        elif isinstance(item, (tuple, list)):
            # Supports both 5-tuple (fname, label, prange, prompts, refs)
            # and 6-tuple (fname, label, prange, idx_csv, prompts, refs)
            fname = str(item[0])
            label = str(item[1])
            panel_hint = str(item[2])
            if len(item) == 5:
                prompts, raw_refs = list(item[3]), list(item[4])
            elif len(item) >= 6:
                prompts, raw_refs = list(item[4]), list(item[5])
            else:
                continue
        else:
            continue

        refs = [(str(r[0]), str(r[1]), str(r[2]) if len(r) > 2 else "") for r in raw_refs]
        records.append(BatchRecord(source=f"{path.name}::{fname}", label=label, refs=refs, prompts=prompts, panel_hint=panel_hint))

    return records


# ---------------------------------------------------------------------------
# Linter Core
# ---------------------------------------------------------------------------

def lint_batch(batch: BatchRecord, report: LintReport) -> None:
    report.batches_checked += 1
    loc_refs = [r for r in batch.refs if _is_location_ref(r[0], r[1], r[2])]
    char_refs = [r for r in batch.refs if not _is_location_ref(r[0], r[1], r[2])]

    # 1. Batch-level ref checks
    if len(batch.refs) > 3:
        report.issues.append(Issue(
            "ERROR", "REF_CAP_EXCEEDED", batch.source, None,
            f"Attached {len(batch.refs)} refs (Flow imageToImage max is 3).",
        ))
    if not loc_refs:
        report.issues.append(Issue(
            "ERROR", "MISSING_LOC_REF", batch.source, None,
            "No mandatory `loc-*.png` location ref attached in workflow batch!",
        ))

    is_vehicle_batch = any(
        VEHICLE_LOC_RE.search(r[0]) or VEHICLE_LOC_RE.search(r[1]) or VEHICLE_LOC_RE.search(r[2])
        for r in loc_refs
    )
    is_ext_only_batch = bool(loc_refs) and all(
        "-ext" in (r[0] + r[1] + r[2]).lower() or "_ext" in (r[0] + r[1] + r[2]).lower()
        for r in loc_refs
    )

    # 2. Per-prompt checks
    for idx, prompt in enumerate(batch.prompts, 1):
        report.prompts_checked += 1

        # 2a. Verify EVERY attached char-*.png ref is explicitly named & anchored in the prompt
        for cid, cname, cpath in char_refs:
            has_fn, has_id = _prompt_mentions_ref(prompt, cid, cname, cpath)
            if not has_fn and not has_id:
                report.issues.append(Issue(
                    "ERROR", "UNANCHORED_CHAR_REF", batch.source, idx,
                    f"Attached character ref `{cname or cid}` is NOT named or described in prompt #{idx} "
                    f"(Flow may hallucinate or drop character likeness — split batch or anchor explicitly!).",
                ))
            elif not has_fn:
                report.issues.append(Issue(
                    "WARN", "CHAR_REF_FILENAME_MISSING", batch.source, idx,
                    f"Character `{cid}` is mentioned by name in prompt #{idx}, but ref filename `{cname}` is not explicitly cited.",
                ))

        # 2b. Verify attached loc-*.png ref is cited in prompt
        for lid, lname, lpath in loc_refs:
            has_fn, _ = _prompt_mentions_ref(prompt, lid, lname, lpath)
            if not has_fn:
                report.issues.append(Issue(
                    "WARN", "UNANCHORED_LOC_REF", batch.source, idx,
                    f"Attached location ref `{lname or lid}` is not explicitly named in prompt #{idx}.",
                ))

        # 2c. Vehicle interior LHD / single steering wheel / forward-facing lock
        if is_vehicle_batch or VEHICLE_IN_TEXT_RE.search(prompt):
            missing_veh = []
            if not LHD_LOCK_RE.search(prompt):
                missing_veh.append("LHD/left-side driver")
            if not SINGLE_WHEEL_LOCK_RE.search(prompt):
                missing_veh.append("single steering wheel")
            if not FORWARD_FACING_LOCK_RE.search(prompt):
                missing_veh.append("forward-facing occupants")
            if missing_veh:
                report.issues.append(Issue(
                    "WARN", "VEHICLE_LHD_LOCK_MISSING", batch.source, idx,
                    f"Vehicle cabin prompt #{idx} missing explicit geometry lock: {', '.join(missing_veh)}.",
                ))

        # 2d. Close-up / OTS / reverse-angle on wide loc-* ref missing CAMERA ANGLE OVERRIDE
        if loc_refs and TIGHT_OR_SHIFTED_SHOT_RE.search(prompt) and not CAMERA_OVERRIDE_RE.search(prompt):
            m = TIGHT_OR_SHIFTED_SHOT_RE.search(prompt)
            shot_word = m.group(0) if m else "tight/OTS shot"
            report.issues.append(Issue(
                "WARN", "CAMERA_OVERRIDE_MISSING", batch.source, idx,
                f"Prompt #{idx} requests `{shot_word}` with wide `{loc_refs[0][1] or loc_refs[0][0]}` "
                f"without `CAMERA ANGLE OVERRIDE — DO NOT reuse the empty wide angle...` phrasing.",
            ))

        # 2e. Indoor hallway/corridor on exterior-only loc-* ref
        if is_ext_only_batch and INTERIOR_HALL_RE.search(prompt):
            report.issues.append(Issue(
                "WARN", "EXT_REF_FOR_INTERIOR", batch.source, idx,
                f"Prompt #{idx} stages an indoor hallway/corridor while only attaching exterior ref `{loc_refs[0][0]}`.",
            ))

        # 2f. Conference/summit crowd population lock
        if SUMMIT_CROWD_RE.search(prompt) and not POPULATED_CROWD_RE.search(prompt):
            report.issues.append(Issue(
                "WARN", "CROWD_LOCK_MISSING", batch.source, idx,
                f"Prompt #{idx} uses a summit/conference/banquet hall without explicitly locking populated background attendees.",
            ))

        # 2g. Forbidden blank-strip / dialogue balloon space phrases
        for label, rx in FORBIDDEN_BLANK_STRIP_PATTERNS:
            if rx.search(prompt):
                report.issues.append(Issue(
                    "ERROR", "FORBIDDEN_BLANK_STRIP", batch.source, idx,
                    f"Prompt #{idx} contains forbidden blank-strip/balloon phrase `{label}`!",
                ))

        # 2h. Flow safety trigger words
        for word, rx in SAFETY_ERROR_RES:
            if rx.search(prompt):
                report.issues.append(Issue(
                    "ERROR", "SAFETY_TRIGGER", batch.source, idx,
                    f"Prompt #{idx} contains Flow safety trigger word `{word}` — rephrase cleanly before generation!",
                ))
        for word, rx in SAFETY_WARN_RES:
            if rx.search(prompt):
                report.issues.append(Issue(
                    "WARN", "SAFETY_ADVISORY", batch.source, idx,
                    f"Prompt #{idx} contains Flow safety advisory word `{word}` — consider safer visual phrasing (e.g., `crimson poppies` instead of `opium`).",
                ))


def collect_targets(inputs: list[str], glob_patterns: str | None = None) -> list[Path]:
    files: list[Path] = []
    seen: set[Path] = set()
    patterns = [p.strip() for p in glob_patterns.split(",")] if glob_patterns else ["*.json"]

    for raw in inputs:
        p = Path(raw)
        if p.is_dir():
            for pat in patterns:
                for match in sorted(p.glob(pat)):
                    rp = match.resolve()
                    if rp not in seen:
                        seen.add(rp)
                        files.append(rp)
        elif p.is_file():
            rp = p.resolve()
            if rp not in seen:
                seen.add(rp)
                files.append(rp)
        else:
            for m in sorted(glob.glob(raw)):
                mp = Path(m).resolve()
                if mp.is_file() and mp not in seen:
                    seen.add(mp)
                    files.append(mp)
    return files


def run_preflight(targets: list[Path]) -> LintReport:
    report = LintReport()
    for path in targets:
        if path.suffix.lower() == ".json":
            lint_batch(load_flow_json(path), report)
        elif path.suffix.lower() == ".py":
            for b in load_python_builder(path):
                lint_batch(b, report)
    return report


def format_report(report: LintReport, verbose: bool = False) -> str:
    lines: list[str] = []
    lines.append("=" * 98)
    lines.append(
        f"PRE-FLIGHT STORYBOARD LINTER — Batches: {report.batches_checked} | "
        f"Prompts: {report.prompts_checked} | ERRORS: {len(report.errors)} | WARNS: {len(report.warnings)}"
    )
    lines.append("=" * 98)

    # Summary by code
    by_code: dict[tuple[str, str], int] = {}
    for iss in report.issues:
        key = (iss.severity, iss.code)
        by_code[key] = by_code.get(key, 0) + 1

    if by_code:
        lines.append("\nSUMMARY BY RULE CODE:")
        for (sev, code), cnt in sorted(by_code.items(), key=lambda kv: (0 if kv[0][0] == "ERROR" else 1, -kv[1], kv[0][1])):
            lines.append(f"  [{sev:<5}] {code:<28} : {cnt}")

    # Per-file rollup
    by_src: dict[str, list[Issue]] = {}
    for iss in report.issues:
        by_src.setdefault(iss.source, []).append(iss)

    if by_src:
        lines.append("\nFINDINGS BY WORKFLOW / FILE:")
        for src, items in sorted(by_src.items()):
            errs = [i for i in items if i.severity == "ERROR"]
            warns = [i for i in items if i.severity == "WARN"]
            lines.append(f"\n  * {src}  (ERRORS: {len(errs)}, WARNS: {len(warns)})")
            for i in errs:
                loc = f"p{i.prompt_idx:02d}" if i.prompt_idx is not None else "BATCH"
                lines.append(f"      [ERROR] {loc} {i.code}: {i.message}")
            if verbose:
                for i in warns:
                    loc = f"p{i.prompt_idx:02d}" if i.prompt_idx is not None else "BATCH"
                    lines.append(f"      [WARN ] {loc} {i.code}: {i.message}")
            else:
                # Compact grouping of repeated WARN codes per workflow so output stays scannable
                w_grouped: dict[str, list[Issue]] = {}
                for i in warns:
                    w_grouped.setdefault(i.code, []).append(i)
                for code, wlist in sorted(w_grouped.items()):
                    pnums = ", ".join(f"p{x.prompt_idx:02d}" if x.prompt_idx is not None else "BATCH" for x in wlist)
                    sample = wlist[0].message
                    if len(wlist) == 1:
                        lines.append(f"      [WARN ] {pnums} {code}: {sample}")
                    else:
                        lines.append(f"      [WARN ] {code} ({len(wlist)} prompts: {pnums}) — e.g. {sample}")
    else:
        lines.append("\nALL CHECKS PASSED CLEANLY — ZERO ERRORS, ZERO WARNINGS!")

    lines.append("=" * 98)
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Pre-flight Flow storyboard & workflow JSON linter.")
    ap.add_argument("inputs", nargs="+", help="Workflow JSONs, build_epNN_wfs.py scripts, globs, or directories.")
    ap.add_argument("--glob", default=None, help="Comma-separated glob pattern(s) when passing a directory.")
    ap.add_argument("--verbose", action="store_true", help="Print every individual warning line.")
    ap.add_argument("--strict", action="store_true", help="Exit non-zero on warnings as well as errors.")
    ap.add_argument("--json", dest="json_out", default=None, help="Optional path to write machine-readable JSON report.")
    args = ap.parse_args(argv)

    targets = collect_targets(args.inputs, args.glob)
    if not targets:
        print("No matching workflow JSON or Python builder files found.", file=sys.stderr)
        return 2

    report = run_preflight(targets)
    print(format_report(report, verbose=args.verbose))

    if args.json_out:
        payload: dict[str, Any] = {
            "batches_checked": report.batches_checked,
            "prompts_checked": report.prompts_checked,
            "error_count": len(report.errors),
            "warn_count": len(report.warnings),
            "issues": [vars(i) for i in report.issues],
        }
        Path(args.json_out).write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    if report.errors:
        return 1
    if args.strict and report.warnings:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

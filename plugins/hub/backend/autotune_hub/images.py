"""Matching a pasted image against a track's verified list.

Exact reference only. A mirror of the same tag on another registry is not
provably the same bytes (a site's own builds may be patched), so the most
the platform offers for a near miss is a suggestion the submitter confirms.
"""

from __future__ import annotations

import re
from typing import Any

from fastapi import HTTPException

# A registry may include a port. Tags are case sensitive, repository paths
# are lowercase, and a digest may pin a tag or stand on its own.
_COMPONENT = r"[a-z0-9]+(?:(?:[._]|__|-+)[a-z0-9]+)*"
_HOST = r"[a-zA-Z0-9](?:[a-zA-Z0-9-]*[a-zA-Z0-9])?"
_REFERENCE = re.compile(
    rf"(?:(?:{_HOST}(?:\.{_HOST})*|\[[a-fA-F0-9:]+\])(?::[0-9]+)?/)?"
    rf"{_COMPONENT}(?:/{_COMPONENT})*"
    r"(?::[a-zA-Z0-9_][a-zA-Z0-9_.-]{0,127})?"
    r"(?:@(?:sha256:[0-9a-f]{64}|sha384:[0-9a-f]{96}|sha512:[0-9a-f]{128}))?"
)


def validate_image(image: str) -> str:
    image = image.strip()
    if len(image) > 255 or not _REFERENCE.fullmatch(image):
        raise ValueError("invalid container image reference (maximum 255 characters)")
    return image


def resolve_track_image(track, wanted, *, recipe=None, engine=None, parsed=None, previous=None):
    """Resolve the final reference and engine for initial entries and evolutions."""
    image = (wanted or "").strip()
    images = track.images or []
    verified = match_image(images, image)
    if not image or (verified is None and not track.allow_custom_image):
        options = ", ".join(str(i.get("image")) for i in images)
        if not image:
            raise HTTPException(422, f"pick one of the track's verified images: {options}")
        hint = suggest_image(images, image)
        suggestion = f" — did you mean {hint['image']}?" if hint else ""
        raise HTTPException(422, f"{image} is not a verified image for this track{suggestion} "
                                 f"(verified: {options})")
    try:
        validate_image(image)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    parsed_engine = (parsed or {}).get("engine")
    if verified is not None:
        resolved = str(verified["engine"])
        if recipe is not None and recipe.engine != resolved:
            raise HTTPException(422, f"the recipe is a {recipe.engine} recipe, and {image} "
                                     f"is verified for {resolved} on this track")
    else:
        resolved = recipe.engine if recipe is not None else engine or parsed_engine
        if not resolved and previous is not None and previous.image == image:
            resolved = previous.engine
        if resolved not in {"sglang", "vllm"}:
            raise HTTPException(422, "specify sglang or vllm for a custom image")
    if any(value and value != resolved for value in (engine, parsed_engine)):
        raise HTTPException(422, f"engine conflicts with the configuration for {image}")
    return image, resolved


def _bare(reference: str) -> str:
    """`registry/org/name:tag` → `name:tag`."""
    return reference.strip().rsplit("/", 1)[-1]


def match_image(images: list[dict[str, Any]], wanted: str) -> dict[str, Any] | None:
    wanted = (wanted or "").strip()
    if not wanted:
        return None
    for entry in images or []:
        if str(entry.get("image", "")).strip() == wanted:
            return entry
    return None


def suggest_image(images: list[dict[str, Any]], wanted: str) -> dict[str, Any] | None:
    """The verified image with the same `name:tag` on a different registry, if
    there is exactly one — a hint, never an automatic substitution."""
    wanted = (wanted or "").strip()
    if not wanted:
        return None
    hits = [e for e in images or [] if _bare(str(e.get("image", ""))) == _bare(wanted)]
    return hits[0] if len(hits) == 1 else None

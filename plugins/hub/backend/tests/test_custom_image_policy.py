from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from autotune_hub.images import resolve_track_image


@pytest.fixture
def track():
    return SimpleNamespace(allow_custom_image=True, images=[{"image": "base", "engine": "sglang"}])


def test_changed_custom_image_requires_engine_or_command(track):
    old = SimpleNamespace(image="old", engine="sglang")
    assert resolve_track_image(track, "old", previous=old) == ("old", "sglang")
    for previous in (None, old):
        with pytest.raises(HTTPException) as error:
            resolve_track_image(track, "new", previous=previous)
        assert error.value.status_code == 422
        assert resolve_track_image(track, "new", parsed={"engine": "vllm"}, previous=previous) == (
            "new", "vllm",
        )
        with pytest.raises(HTTPException):
            resolve_track_image(track, "new", engine="sglang", parsed={"engine": "vllm"},
                                previous=previous)


def test_restricted_track_rechecks_previous_and_recipe_images(track):
    old = SimpleNamespace(image="custom", engine="vllm")
    assert resolve_track_image(track, old.image, recipe=old) == (old.image, old.engine)
    track.allow_custom_image = False
    for fields in ({"previous": old}, {"recipe": old}, {"engine": "vllm"}):
        with pytest.raises(HTTPException) as error:
            resolve_track_image(track, old.image, **fields)
        assert error.value.status_code == 422
    assert resolve_track_image(track, "base", previous=old) == ("base", "sglang")
    with pytest.raises(HTTPException):
        resolve_track_image(track, "base", recipe=old)


def test_probe_falls_back_only_when_no_track_image_is_available(track, monkeypatch):
    from autotune_hub.weights import image_of

    monkeypatch.setenv("AUTOTUNE_HUB_WEIGHTS_PROBE_IMAGE", "  ")
    assert image_of(track) == "base"
    track.images = []
    assert image_of(track) == "docker.io/library/busybox:1.37.0"
    monkeypatch.setenv("AUTOTUNE_HUB_WEIGHTS_PROBE_IMAGE", " local/probe:1 ")
    track.images = [{"image": " "}, {"image": "preferred"}]
    assert image_of(track) == "preferred"

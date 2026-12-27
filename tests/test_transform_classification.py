"""Regression coverage for volume-only and tensor transform metadata."""

import albumentations as A
import pytest

from albu_spec import get_all_transforms_metadata, get_transform_metadata
from tests.test_utils import SPATIAL_FIELD_TARGETS_2D, SPATIAL_FIELD_TARGETS_3D, get_expected_targets


@pytest.mark.parametrize(
    ("transform_class", "expected_group", "expected_targets"),
    [
        (A.Anisotropy3D, "transforms_3d", {"volume"}),
        (A.ToTensor3D, "transforms_3d", {"volume", "mask3d", *SPATIAL_FIELD_TARGETS_3D}),
        (A.ToTensorV2, "dual", {"image", "mask", *SPATIAL_FIELD_TARGETS_2D}),
    ],
)
def test_concrete_transform_classification(transform_class, expected_group, expected_targets):
    """Concrete transforms retain their supported targets in a usable catalog group."""
    metadata = get_transform_metadata(transform_class)
    assert metadata.transform_type == expected_group, f"Unexpected group for {metadata.name}"
    assert metadata.targets == get_expected_targets(*expected_targets), f"Unexpected targets for {metadata.name}"
    assert metadata.supported_bbox_types is None, f"{metadata.name} does not accept bounding boxes"

    collection = get_all_transforms_metadata()
    matches = [item.name for item in getattr(collection, expected_group)]
    assert matches.count(metadata.name) == 1, f"{metadata.name} must occur once in {expected_group}"
    assert metadata.name not in {item.name for item in collection.unknown}, f"{metadata.name} remained unknown"


def test_collection_excludes_volume_base_class():
    """The public collection contains concrete transforms, not the volume base."""
    names = {item.name for item in get_all_transforms_metadata().get_all()}
    assert "VolumeOnlyTransform" not in names, "VolumeOnlyTransform is an abstract base, not an augmentation"


def test_collection_reports_an_exported_alias_once(monkeypatch):
    """An alias does not add a second entry for the canonical class."""
    monkeypatch.setattr(A, "HorizontalFlipAlias", A.HorizontalFlip, raising=False)

    names = [item.name for item in get_all_transforms_metadata().get_all()]

    assert names.count("HorizontalFlip") == 1

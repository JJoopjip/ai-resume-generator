import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import claim_slug  # noqa: E402


def test_first_claim_is_base(tmp_path):
    assert claim_slug.claim("acme-analyst-2026-12-13", str(tmp_path)) == "acme-analyst-2026-12-13"
    assert (tmp_path / "acme-analyst-2026-12-13").is_dir()


def test_collision_gets_b_then_c_and_never_reuses(tmp_path):
    got = [claim_slug.claim("x-1", str(tmp_path)) for _ in range(3)]
    assert got == ["x-1", "x-1-b", "x-1-c"]


def test_bad_slug_rejected(tmp_path):
    import pytest
    with pytest.raises(ValueError):
        claim_slug.claim("../evil", str(tmp_path))

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from filter_vus import is_missense


def test_missense_only():
    assert is_missense("NM_1(GENE):c.1A>G (p.Arg12His)")
    assert not is_missense("NM_1(GENE):c.1A>G (p.Arg12Arg)")
    assert not is_missense("NM_1(GENE):c.1A>G (p.Arg12Ter)")
    assert not is_missense("NM_1(GENE):c.1+1G>A")

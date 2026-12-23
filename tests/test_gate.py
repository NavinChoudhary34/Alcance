# Deliberately failing test: proves CI blocks merging when tests fail
def test_gate_blocks_merge():
    assert 1 == 2

# First test: proves the package imports, so CI has something real to run
def test_package_imports():
    import alcance  # fails if the src layout or packaging is broken

    assert alcance is not None

from core import next_gap, fingerprint

def test_first_gap():
    assert '品牌' in next_gap({})
    assert '菜单' in next_gap({'brand': 'provided'})

def test_ready():
    assert next_gap(dict(brand='a', menu='b', campaign='c', post_plan='d')) is None

def test_fingerprint():
    assert fingerprint({'a': 1, 'b': 2}) == fingerprint({'b': 2, 'a': 1})
    assert fingerprint({'brand': 'a'}) != fingerprint({'brand': 'b'})

from state_diff import plan
assert plan({'a': 1, 'b': 2}, {'a': 3, 'c': 4}) == {'create': ['c'], 'delete': ['b'], 'update': ['a']}
assert plan({}, {}) == {'create': [], 'delete': [], 'update': []}
print('Plan tests passed')

def plan(current, desired):
    return {'create': sorted(desired.keys() - current.keys()), 'delete': sorted(current.keys() - desired.keys()), 'update': sorted((k for k in current.keys() & desired.keys() if current[k] != desired[k]))}
if __name__ == '__main__':
    print(plan({'db': {'size': 1}, 'old': {}}, {'db': {'size': 2}, 'api': {}}))

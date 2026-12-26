"""Build an infrastructure change plan, include before/after details, calculate change counts and enforce review requirements for destructive candidates."""
from app import plan

def run(data):
    current = data['current']
    desired = data['desired']
    delta = plan(current, desired)
    details = []
    for action, names in delta.items():
        for name in names:
            details.append({'action': action, 'resource': name, 'before': current.get(name), 'after': desired.get(name), 'requires_review': action == 'delete'})
    return {'changes': details, 'counts': {k: len(v) for k, v in delta.items()}, 'ready_for_review': not any((r['requires_review'] for r in details)), 'unchanged': sorted((k for k in current.keys() & desired.keys() if current[k] == desired[k]))}

"""Reversible infrastructure changes with state equivalence checks."""

from copy import deepcopy

def diff(before,after):
    actions=[]
    for key in sorted(before.keys()|after.keys()):
        if key not in after: actions.append({"op":"delete","key":key,"previous":before[key]})
        elif key not in before: actions.append({"op":"create","key":key,"value":after[key]})
        elif before[key]!=after[key]: actions.append({"op":"update","key":key,"previous":before[key],"value":after[key]})
    return actions
def apply(state,actions):
    result=deepcopy(state)
    for action in actions:
        if action["op"]=="delete": result.pop(action["key"])
        else: result[action["key"]]=deepcopy(action["value"])
    return result

def analyze(data):
    original,desired=data["current"],data["desired"]
    plan=diff(original,desired)
    updated=apply(original,plan)
    rollback=diff(updated,original)
    return {"plan":plan,"rollback":rollback,"forward_verified":updated==desired,
            "rollback_verified":apply(updated,rollback)==original}

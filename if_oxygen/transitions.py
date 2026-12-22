"""Frame-accurate transition primitives."""
TRANSITIONS={"cut":0,"fade":12,"flash":4,"whip":8,"impact":6,"zoom":10}
def frames(kind:str)->int:return TRANSITIONS.get(kind,8)
def choose(previous:str,current:str)->str:
    if current=="impact": return "impact"
    if previous=="establish": return "cut"
    if previous=="impact": return "flash"
    return "cut"

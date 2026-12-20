"""Protect the opaque crown shell from destructive hair-card decimation."""
from collections import defaultdict

def split_crown(points,faces):
    """Find the connected hair component containing the highest scalp vertex.

    Keep its authored topology; lower braid/strand cards remain reducible.
    UV indices and original winding are preserved.
    """
    adj=defaultdict(set)
    for face in faces:
        a,b,c=(i for i,_ in face)
        adj[a].update((b,c));adj[b].update((a,c));adj[c].update((a,b))
    top=max(adj,key=lambda i:points[i][1]);stack=[top];seen={top}
    while stack:
        i=stack.pop()
        for n in adj[i]-seen:seen.add(n);stack.append(n)
    crown=[];rest=[]
    for f in faces:
        (crown if f[0][0] in seen else rest).append(f)
    assert crown and rest and len(crown)<len(faces)
    return crown,rest

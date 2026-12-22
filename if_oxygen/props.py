"""Procedural 2D/2.5D prop library used by the cinematic renderer."""
PROPS={
 "box":{"shape":"box","w":0.35,"h":0.35},
 "rock":{"shape":"rock","w":0.42,"h":0.26},
 "tree":{"shape":"tree","w":0.8,"h":1.8},
 "cloud":{"shape":"cloud","w":1.6,"h":0.55},
 "sun":{"shape":"sun","w":0.35,"h":0.35},
 "platform":{"shape":"platform","w":1.5,"h":0.12},
 "planet":{"shape":"planet","w":1.1,"h":1.1},
 "explosion":{"shape":"explosion","w":0.9,"h":0.9},
 "starfield":{"shape":"starfield","w":2.0,"h":2.0},
}
def spec(kind): return PROPS.get(kind,PROPS["box"]).copy()

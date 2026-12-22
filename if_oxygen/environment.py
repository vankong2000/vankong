"""Procedural environment catalog and depth-layer contracts."""
ENVIRONMENTS={
"world":{"sky":1,"far":2,"mid":4,"props":["sun","cloud","tree","rock","platform","box"]},
"night":{"sky":1,"far":2,"mid":4,"props":["moon","cloud","tree","building","lamp"]},
"city":{"sky":1,"far":3,"mid":6,"props":["building","road","lamp","car","sign"]},
"room":{"sky":1,"far":2,"mid":5,"props":["wall","floor","window","table","box"]},
"forest":{"sky":1,"far":4,"mid":7,"props":["tree","rock","bush","branch","fog"]},
"mountain":{"sky":1,"far":5,"mid":8,"props":["mountain","rock","cloud","fog"]},
"space":{"sky":1,"far":4,"mid":7,"props":["planet","star","asteroid","nebula"]},
"laboratory":{"sky":1,"far":3,"mid":6,"props":["machine","screen","table","tube","light"]},
"road":{"sky":1,"far":3,"mid":6,"props":["road","car","sign","tree","lamp"]},
}
LAYERS=["background","sky","far","midground","character","props","foreground","particles","atmosphere","fx","subtitles"]

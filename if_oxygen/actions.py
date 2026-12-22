"""Production action library manifest used by the director and future rig backends."""
ACTIONS=[
"idle","walk","run","sprint","jump","fall","land","slip","hit","push","pull",
"look","point","wave","fear","surprise","confusion","anger","laugh","cry",
"fight","dodge","throw","catch","carry","climb","crawl","fly","float","react"
]
BLENDS={"run->idle":8,"run->look":10,"jump->fall":6,"fall->land":8,"hit->react":5,"idle->run":10}
REACTIONS={"surprise":"react","fear":"react","shocked":"react","confusion":"react","anger":"react"}

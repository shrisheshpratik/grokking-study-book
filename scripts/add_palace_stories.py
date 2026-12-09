import io, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
P = r"C:\Shri\Temp\grokking-study\scripts\engine\app.js"
src = io.open(P, encoding="utf-8").read()
STORIES = {
    "The Grand Library": ("The Locked Reading Room", "You are the new librarian. The reading-room key is hidden somewhere in the library; twenty clues along the shelves lead from the entrance to the locked door — each station is the next clue."),
    "The Observatory Tower": ("The Astronomer's Ascent", "Tonight a comet passes. Climb the observatory floor by floor, halving your search at every level, and reach the telescope before it fades."),
    "The Market Square": ("Market Day: Win the Golden Token", "One market day, one golden token at the far gate. Your basket fills and empties as you pass the club door, the tournament, the great scales, and the packing stall."),
    "The Wardrobe Maze": ("Dressing for the Royal Ball", "The ball is tonight. In the wardrobe maze you try outfit after outfit, chalk-marking turns and erasing dead ends until the perfect combination stands in the mirror."),
    "The Suitcase Factory": ("Packing for the Expedition", "Tomorrow you leave. Bench by bench through the factory, your suitcase fills using labels from earlier benches — nothing is ever packed twice."),
    "The Scheduler's Office & Rope Workshop": ("Running Festival Day", "You are today's festival manager: bookings by finishing time, farthest-leap corridors, cookie jars, rope piles, and the swap desk — every greedy call, acted live."),
    "The Family Garden & Dictionary Vault": ("The Family Reunion", "The whole family gathers under the great tree: news flows down, reports flow up, generations stand on terraced floors — and below the garden, word-tunnels branch letter by letter."),
    "The City Map Room": ("The Night Courier", "One glowing parcel, one night, a wall-sized city map. Street by street you race for fewest steps, then cheapest tolls, then the route that uses every road once."),
    "The Coat-Check & Notebook Archive": ("The Lost Red Coat Mystery", "A red coat vanished from the coat-check tonight. Ticket notebook in hand, you trace it station by station through the archive's shelves and ledgers."),
    "The Light-Switch Laboratory": ("Restoring Power After the Blackout", "The lab went dark at midnight. Bench by bench — toggle walls, strainer, measuring jugs, surveying terrace — you bring every system back to life."),
}
for name, (title, premise) in STORIES.items():
    anchor = f'name: "{name}"'
    assert anchor in src, name
    src = src.replace(anchor + ",", anchor + f', story: "{title}", premise: "{premise}",', 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(src)
print("palace stories injected:", len(STORIES))

import io, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
P = r"C:\Shri\Temp\grokking-study\scripts\engine\app.js"
src = io.open(P, encoding="utf-8").read()
STORIES = {
    "The Grand Library": ("Pip and the Locked Reading Room", "Pip, a tiny round robot courier, must deliver a glowing parcel to the Palace of Memory before sunrise. Past the hills lies the Grand Library, where the first clue is hidden between the shelves."),
    "The Observatory Tower": ("Pip Climbs the Observatory Tower", "Carrying the parcel, Pip climbs the tower floor by floor. From the top, the telescope will show the safest road across the valley."),
    "The Market Square": ("Market Day: Win the Golden Token", "To cross the river bridge, Pip needs the market's golden token. One busy market day stands between Pip and the bridge keeper."),
    "The Wardrobe Maze": ("The Wardrobe Maze", "Beyond the bridge, a wardrobe maze guards the shortcut. Pip must find the right disguise quickly — the guards are watching."),
    "The Suitcase Factory": ("Packing for the Expedition", "Pip's parcel needs a magic suitcase that never loses anything. The factory packs it bench by bench, each bench using labeled boxes from the bench before."),
    "The Scheduler's Office & Rope Workshop": ("Running Festival Day", "Pip arrives during the village festival. Help run the day — bookings, boats, ropes — and the mayor will open the mountain road."),
    "The Family Garden & Dictionary Vault": ("The Family Reunion", "Under the great tree, Pip's robot family is having its yearly reunion. Grandmother Robot knows a shortcut — but it lies through the word vault below the garden."),
    "The City Map Room": ("The Night Courier", "The final city sleeps. Pip races the glowing parcel street by street across the great wall map, using every road wisely before dawn."),
    "The Coat-Check & Notebook Archive": ("The Lost Red Coat Mystery", "At the palace gates, the keeper's red coat is missing — and without it, the gate stays locked. Pip's ticket notebook holds the trail."),
    "The Light-Switch Laboratory": ("Restoring Power to the Palace of Memory", "The palace itself is dark. Bench by bench, Pip restores power — toggle by toggle — until the great door lights up and the parcel comes home."),
}
for name, (title, premise) in STORIES.items():
    # replace existing story/premise values for this theme entry
    import re
    pat = re.compile(r'(name: "' + re.escape(name) + r'", story: ")[^"]*(", premise: ")[^"]*(")')
    src2, n = pat.subn(lambda m: m.group(1) + title + m.group(2) + premise + m.group(3), src, count=1)
    assert n == 1, name
    src = src2
# index lede: one-quest framing
src = src.replace(
    "Ancient memory champions memorize hundreds of items by placing each one in a vivid scene along a familiar walk. Here, each of the ten Parts is a place, and every pattern is a station on its journey",
    "Ancient memory champions memorize hundreds of items by placing each one in a vivid scene along a familiar walk. Here, all ten Parts belong to ONE story: Pip the tiny robot courier racing the sunrise to deliver a glowing parcel. Every pattern is a station on Pip's road")
io.open(P, "w", encoding="utf-8", newline="\n").write(src)
print("master story injected for", len(STORIES), "palaces")

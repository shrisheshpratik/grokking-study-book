import json

path = r"C:\Shri\Temp\grokking-study\content\atlas\A.json"
with open(path, encoding="utf-8") as f:
    data = json.load(f)

palaces = {
 "A1": "At the far ends of the longest shelf stand two librarians in green aprons, one at the smallest book and one at the largest. They add the two end books: too small, so the left librarian crosses the smallest book off the list forever - it could never pair up. Too big, and the right librarian crosses off the largest. A red warning sign on the desk reads: only works when the shelf is sorted smallest-first.",
 "A2": "In the same aisle, a quick scout librarian walks ahead reading every book while a slower placer librarian writes only the keepers into the empty slots behind. The scout never steps on the placer's fresh writing, so no keeper is lost. A yellow caution tape reads: the placer must never walk ahead of the scout, or an unread book gets erased.",
 "A3": "Three librarians stand at moving markers along one shelf: a low marker for the zeros, a high marker for the twos, and a scanner in the middle. Each book is placed in its pile the moment it is seen, and the piles grow inward from both ends. A placard warns: after swapping a book in from the right side, freeze the scanner - that swapped book is still unknown.",
 "A4": "Two runners chase each other along a chain of boxes that each point to one next box: a slow tortoise and a fast rabbit. If a loop exists, the rabbit laps and meets the tortoise inside it; then the tortoise walks back to the first box and both move one step to find the loop's door. A sign on the wall reads: every box must have only one next box, or the chase goes wrong.",
 "A5": "A fast hiker and a slow hiker walk the same one-way chain of boxes from the front door. When the fast hiker reaches the last box, the slow hiker is standing exactly at the middle; for a box k from the end, give the fast hiker a k-box head start first. A bookmark on the desk warns: count the head start exactly, or you land one box too soon.",
 "A6": "A train window of fixed width glides along the shelf, and only the book entering and the book leaving change what you see inside. The librarian updates the sum by adding one and dropping one, never recounting the whole window. A sticky note warns: this easy slide works for sums; for the biggest book in each window you need the VIP line instead.",
 "A7": "A rubber band of books stretches to the right as long as the rule holds, then snaps back from the left when it breaks. Each end moves only forward, so the band never re-stretches the same ground twice. A red sign reads: the rule must break in only one direction when a book is added; with mixed signs the band lies.",
 "A8": "A librarian keeps a checklist of required ingredients on a clipboard while a window of books slides along the shelf. She only shrinks the window while every ingredient is fully stocked, tracking how many are satisfied with a single counter. A note warns: do not shrink before the checklist is complete, or the smallest window is missed.",
 "A9": "In the VIP line, a taller newcomer makes every shorter person behind them irrelevant, and the person at the front is always the tallest still inside the window. Each book enters and leaves the line once, so the whole walk is fast. A plaque warns: when a door closes and another opens at the same moment, the closing one leaves first, or the count lies.",
 "A10": "A waiting line of books where each new arrival resolves everyone shorter than them in one sweep, while the tall ones keep waiting. A stack holds only the books still waiting for an answer, in order. A sign warns: do not forget the zero-height sentinel at the end, or the tallest bars are never resolved.",
 "A11": "A librarian keeps a running tab of book values and checks how many times an earlier tab balance would make the difference equal the target. A ledger notebook remembers every earlier balance. A warning card reads: forget the zero balance at the very start, and every stretch beginning at the first book is missed.",
 "A12": "Along a long shelf, a librarian marks where a faucet turns on with a plus and where it turns off with a minus, one shelf past the last book. One walk adding up the marks gives the water level at every point. A tag warns: mark the off-switch one shelf too early, and the faucet never stops.",
 "A13": "Guests arrive with name tags that are chair numbers, and each knows their own chair in the reading room. The librarian swaps guests until everyone is seated or a chair is taken twice, and the mismatches reveal the missing or duplicate guest. A sign reads: this only works when every name is a chair number; strangers are left standing.",
 "A14": "A one-way street of signposts is turned around by relinking each sign to point the other way, always saving the next sign before the flip. Three markers - previous, current, next - do the work with almost no extra room. A warning reads: save the next sign before you flip, or the rest of the street is lost.",
 "A15": "A deck of book-boxes is shuffled by cutting it in half, flipping one half, and interleaving - three simple moves that build many shuffles. A dummy anchor holds the merge steady while the tail always points at the last joined box. A note warns: skip the anchor, and the first book of the merge is lost.",
 "A16": "An election in the library where each vote for the majority candidate is cancelled by a vote for another, leaving the majority as the last one standing. One candidate and one counter suffice when someone has more than half. A placard warns: when looking for more than one-third, the survivors must be counted again, or a false winner stands.",
 "A17": "Each day the librarian decides whether to extend the winning streak of book sums or start a new one, and the best streak so far is the answer. Two running numbers walk the shelf once. A sign warns: for products, track the worst streak too, or a negative flip is missed.",
 "A18": "Each book's score depends on neighbors to its left and right, so the librarian does one sweep left-to-right and one sweep right-to-left, then combines them. A single running variable on the second sweep keeps the shelf clear of extra notebooks. A note warns: store the whole right side instead of folding it, and the shelf fills with extra notebooks.",
 "A19": "Overlapping calendar events on the reading-desk schedule are merged by walking them sorted by start time and extending the current meeting when the next one overlaps. A single sweep makes overlaps local. A sign warns: skip the sort, and overlaps hide anywhere, not just next door.",
 "A20": "Meeting doors opening add one to the room count and closing doors subtract one, as the librarian walks the timeline. The peak of the running count is the most rooms needed at once. A plaque warns: open a door before closing one at the same moment, and the room count lies.",
}

count = 0
for p in data["patterns"]:
    pid = p["id"]
    # rebuild dict with palace inserted after mnemonic
    new = {}
    for k, v in p.items():
        new[k] = v
        if k == "mnemonic":
            new["palace"] = palaces[pid]
    # if no mnemonic, append at end
    if "palace" not in new:
        new["palace"] = palaces[pid]
    p.clear()
    p.update(new)
    count += 1

with open(path, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
    f.write("\n")

print(count)

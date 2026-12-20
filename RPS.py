# Strategy: model each opponent type from the history of both players,
# keep the models that still match every observed opponent move, and
# play the move that beats their predicted next move. If no model
# matches (for example, opponent state carried over from an earlier
# match), fall back to predicting from recent opponent sequences.

MOVES = ["R", "P", "S"]
COUNTER = {"R": "P", "P": "S", "S": "R"}
BEATS = {"R": "S", "P": "R", "S": "P"}


def _predictions(my_history):
    t = len(my_history)
    # quincy: fixed cycle
    quincy = ["R", "R", "P", "P", "S"][(t + 1) % 5]
    # kris: beats my previous move
    kris = "P" if t == 0 else COUNTER[my_history[-1]]
    # mrugesh: beats the most frequent of my last ten entries
    # (the opening entry is ""); ties may resolve either way
    entries = ([""] + my_history)[-10:]
    counts = {m: entries.count(m) for m in set(entries)}
    best = max(counts.values())
    mrugesh = {
        COUNTER["S" if m == "" else m]
        for m, c in counts.items() if c == best
    }
    # abbey: predicts my next move from my previous move's transitions
    seen = ["R"] + my_history
    pairs = {}
    for a, b in zip(seen, seen[1:]):
        pairs[a + b] = pairs.get(a + b, 0) + 1
    prev = "R" if t == 0 else my_history[-1]
    predicted_mine = max(MOVES, key=lambda m: pairs.get(prev + m, 0))
    abbey = COUNTER[predicted_mine]
    return {
        "quincy": {quincy},
        "kris": {kris},
        "mrugesh": mrugesh,
        "abbey": {abbey},
    }


def _markov_guess(opp_history):
    for order in (4, 3, 2, 1):
        if len(opp_history) > order:
            context = opp_history[-order:]
            counts = {m: 0 for m in MOVES}
            for i in range(len(opp_history) - order):
                if opp_history[i:i + order] == context:
                    counts[opp_history[i + order]] += 1
            if max(counts.values()):
                return max(MOVES, key=lambda m: counts[m])
    return "R"


def player(prev_play, state={}):
    if prev_play == "":
        state.clear()
        state.update(my=[], opp=[], candidates=set(_predictions([])),
                     last_predictions=None)
    elif state.get("last_predictions") is not None:
        state["opp"].append(prev_play)
        state["candidates"] = {
            name for name in state["candidates"]
            if prev_play in state["last_predictions"][name]
        }

    predictions = _predictions(state["my"])
    state["last_predictions"] = predictions

    if state["candidates"]:
        def score(move):
            total = 0.0
            for name in state["candidates"]:
                options = predictions[name]
                for option in options:
                    if BEATS[move] == option:
                        total += 2.0 / len(options)
                    elif move == option:
                        total += 1.0 / len(options)
            return total
        guess = max(MOVES, key=score)
    else:
        guess = COUNTER[_markov_guess(state["opp"])]

    state["my"].append(guess)
    return guess

"""Small API example. This rule is for mechanics checks, with no claimed edge."""
from docs.research.simulation.expiry_replay.engine import Intent


def make_entry(parameters):
    movement = parameters.get("movement", 5)
    limit_ticks = parameters.get("limit_ticks", 1)

    def enter(view):
        bars = view.bars(view.spot)
        minute = int(view.clock) // 60
        previous, latest = bars.get(minute - 1), bars.get(minute)
        if previous is None or latest is None:
            return None
        close = latest[3]
        move = close - previous[3]
        if abs(move) < movement:
            return None
        kind = "CE" if move > 0 else "PE"
        selected = sorted((abs(m["strike"] - close), token) for token, m in view.options.items()
                          if m["type"] == kind)
        for _, token in selected:
            q = view.quote(token)
            if q is not None and q.bid and q.ask:
                ceiling = q.ask[0][0] + limit_ticks * view.tick
                return Intent(token, ceiling, "example-two-completed-bars")
        return None

    return enter


def make_bar_entry(parameters):
    movement = parameters.get("movement", 5)
    buffer_ticks = parameters.get("limit_ticks", 2)

    def enter(view):
        bars = view.bars(view.spot)
        if len(bars) < 2 or bars[-1].start != bars[-2].end:
            return None
        move = bars[-1].close - bars[-2].close
        if abs(move) < movement:
            return None
        kind = "CE" if move > 0 else "PE"
        menu = sorted((abs(meta["strike"] - bars[-1].close), token)
                      for token, meta in view.options.items() if meta["type"] == kind)
        for _, token in menu:
            bar = view.latest(token)
            if bar is not None and bar.end == bars[-1].end:
                ticks = round(bar.close * 100 / view.tick) + buffer_ticks
                return Intent(token, ticks * view.tick, "example-completed-breeze-bars")
        return None
    return enter

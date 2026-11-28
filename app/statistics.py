def calculate_statistics(events, duration_ms):
    downs = [event for event in events if event.event_type == "KEY_DOWN"]
    intervals = [second.active_time_ms - first.active_time_ms for first, second in zip(downs, downs[1:])]
    return {
        "down": len(downs),
        "up": len(events) - len(downs),
        "keys": len({event.key for event in events}),
        "average": sum(intervals) / len(intervals) if intervals else None,
        "minimum": min(intervals) if intervals else None,
        "maximum": max(intervals) if intervals else None,
        "duration_ms": duration_ms,
    }
from dataclasses import asdict, dataclass


@dataclass(frozen=True, slots=True)
class KeyEvent:
    sequence_id: int
    timestamp_ns: int
    relative_time_ms: float
    active_time_ms: float
    event_type: str
    key: str

    def to_dict(self):
        return asdict(self)
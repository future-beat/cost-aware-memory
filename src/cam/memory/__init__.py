from .base import MemoryDesign, Turn
from .full_history import FullHistory
from .summarised import Summarised
from .retrieval import Retrieval
from .task_state import TaskState, TaskStateForced, TaskStateForcedSameTurn

DESIGNS: dict[str, type[MemoryDesign]] = {
    "full_history": FullHistory,
    "summarised": Summarised,
    "retrieval": Retrieval,
    "task_state": TaskState,
    "task_state_forced": TaskStateForced,
    "task_state_forced_sameturn": TaskStateForcedSameTurn,
}

__all__ = ["MemoryDesign", "Turn", "DESIGNS", "FullHistory", "Summarised", "Retrieval", "TaskState", "TaskStateForced", "TaskStateForcedSameTurn"]

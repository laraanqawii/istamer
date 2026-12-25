from dataclasses import dataclass, field
@dataclass(frozen=True)
class Employee:
    id: str
    name: str
    skills: tuple[str, ...]
    team: str
    shift_start: int = 480
    shift_end: int = 960
    availability: str = 'UNKNOWN'
    confirmed_at: int | None = None
    remote_ready: bool = False
    remote_supported: bool = False
    workplace_access: bool = True
    safe_for_demo: bool = False
    confirmed_until: int | None = None
@dataclass(frozen=True)
class Task:
    id: str
    title: str
    employee_id: str
    skill: str
    start: int
    end: int
    deadline: int
    critical: bool = True
    priority: int = 1
    remote_supported: bool = False
    arrangement: str = 'ONSITE'
    obstacle: bool = False
    active: bool = True
    optional_skills: tuple[str, ...] = ()
    flexible_slot: bool = False
    safe_for_demo: bool = False
    deadline_changeable: bool = False
    original_deadline: int | None = None
    extension_history: tuple = ()
    affected_critical: bool = False
    completed_at: int | None = None
@dataclass(frozen=True)
class Settings:
    max_tasks: int
    validity_minutes: int
    timeout_minutes: int
    max_extension_minutes: int
@dataclass(frozen=True)
class Action:
    task_id: str
    employee_id: str
    kind: str
    start: int
    end: int
    arrangement: str
    reason: str
    new_deadline: int | None = None
@dataclass
class Plan:
    id: str
    version: int
    actions: list[Action] = field(default_factory=list)
    unresolved: dict[str,str] = field(default_factory=dict)
    status: str = 'PENDING_APPROVAL'
    errors: list[str] = field(default_factory=list)

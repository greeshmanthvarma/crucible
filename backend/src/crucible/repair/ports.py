"""Host-only repair effects. Role models never choose authority or credentials."""

from dataclasses import dataclass
from typing import Protocol
from uuid import UUID

from crucible.repair.identity import RuntimeIdentity


@dataclass(frozen=True)
class AdmissionCheck:
    ok: bool
    code: str | None
    detail: str
    retryable: bool = False


@dataclass(frozen=True)
class WorktreeIdentity:
    path: str
    branch: str


@dataclass(frozen=True)
class PRIdentity:
    number: int
    url: str
    state: str
    head_sha: str


class RepairAdmissionGitPort(Protocol):
    async def main_identity(self) -> RuntimeIdentity: ...
    async def check_fresh_main(self) -> AdmissionCheck: ...
    async def create_worktree(
        self, repair_id: UUID, baseline_commit: str
    ) -> WorktreeIdentity: ...


class RepairAdmissionGitHubPort(Protocol):
    async def list_open_repairs(self) -> tuple[PRIdentity, ...]: ...


class RepairGitHubPort(RepairAdmissionGitHubPort, Protocol):
    async def push_branch(self, branch: str, head_sha: str) -> None: ...
    async def find_pr(self, head: str, base: str) -> PRIdentity | None: ...
    async def create_pr(
        self, head: str, base: str, title: str, body: str
    ) -> PRIdentity: ...
    async def ensure_label(self, pr_number: int, label: str) -> None: ...


class RepairScheduler(Protocol):
    async def submit(self, repair_id: UUID) -> None: ...
    async def stop(self, repair_id: UUID) -> None: ...


class RepairWorkerRecovery(Protocol):
    async def stop_jobs(self, job_ids: tuple[UUID, ...]) -> None: ...

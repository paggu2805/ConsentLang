"""Abstract Syntax Tree node definitions for ConsentLang."""

from dataclasses import dataclass, field
from datetime import date


@dataclass(frozen=True)
class Node:
    line: int


@dataclass(frozen=True)
class PolicyDecl(Node):
    name: str


@dataclass(frozen=True)
class VersionDecl(Node):
    version: str


@dataclass(frozen=True)
class DefaultDecl(Node):
    decision: str


@dataclass(frozen=True)
class DataDecl(Node):
    name: str
    classification: str


@dataclass(frozen=True)
class PurposeDecl(Node):
    name: str


@dataclass(frozen=True)
class GrantDecl(Node):
    data: str
    purpose: str
    on: date
    expires: date | None


@dataclass(frozen=True)
class DenyDecl(Node):
    data: str
    purpose: str
    on: date


@dataclass(frozen=True)
class WithdrawDecl(Node):
    data: str
    purpose: str
    on: date


@dataclass(frozen=True)
class RequestDecl(Node):
    data: str
    purpose: str
    at: date


@dataclass(frozen=True)
class CheckDecl(Node):
    target: str = "ALL"


@dataclass(frozen=True)
class ExplainDecl(Node):
    target: str = "ALL"


@dataclass(frozen=True)
class Program(Node):
    statements: list[Node] = field(default_factory=list)

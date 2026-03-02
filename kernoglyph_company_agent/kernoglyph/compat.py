from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Callable


def model_dump(obj: Any) -> dict[str, Any]:
    if hasattr(obj, "model_dump"):
        return obj.model_dump()
    if hasattr(obj, "__dataclass_fields__"):
        return asdict(obj)
    return dict(obj.__dict__)


class MiniCompiledGraph:
    def __init__(self, graph: "MiniStateGraph"):
        self.graph = graph

    def invoke(self, state: Any) -> Any:
        node = self.graph.entry
        while node != "__end__":
            state = self.graph.nodes[node](state)
            if node in self.graph.conditional:
                router, mapping = self.graph.conditional[node]
                node = mapping[router(state)]
            else:
                node = self.graph.edges.get(node, "__end__")
        return state


class MiniStateGraph:
    def __init__(self, _state_type: Any):
        self.nodes: dict[str, Callable[[Any], Any]] = {}
        self.edges: dict[str, str] = {}
        self.conditional: dict[str, tuple[Callable[[Any], str], dict[str, str]]] = {}
        self.entry: str | None = None

    def add_node(self, name: str, fn: Callable[[Any], Any]) -> None:
        self.nodes[name] = fn

    def set_entry_point(self, name: str) -> None:
        self.entry = name

    def add_edge(self, src: str, dst: str) -> None:
        self.edges[src] = dst

    def add_conditional_edges(self, src: str, router: Callable[[Any], str], mapping: dict[str, str]) -> None:
        self.conditional[src] = (router, mapping)

    def compile(self) -> MiniCompiledGraph:
        return MiniCompiledGraph(self)

"""chapter_35/tool_search.py"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class ToolDef:
    name: str
    description: str
    schema: dict
    server: str
    scopes: frozenset[str]


@dataclass(slots=True)
class RunToolset:
    allowed_scopes: frozenset[str]          # from Chapter 34's intersection
    loaded: dict[str, ToolDef] = field(default_factory=dict)
    max_loaded: int = 25


class ToolRegistry:
    def __init__(self, tools: list[ToolDef], embed, index):
        self.tools = {t.name: t for t in tools}
        self.embed, self.index = embed, index

    def search(self, run: RunToolset, query: str, k: int = 5) -> list[ToolDef]:
        hits = self.index.nearest(self.embed(query), k=k * 3)
        results: list[ToolDef] = []
        for name in hits:
            tool = self.tools[name]
            if not tool.scopes <= run.allowed_scopes:
                continue                    # never offer what the run cannot use
            results.append(tool)
            if len(results) == k:
                break
        for tool in results:
            if len(run.loaded) < run.max_loaded:
                run.loaded[tool.name] = tool
        return results

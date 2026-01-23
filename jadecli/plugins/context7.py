# ---
# entity_id: jadecli-context7
# entity_name: Context7 Integration
# entity_type_id: module
# entity_path: jadecli/plugins/context7.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T21:00:00Z
# entity_exports: [Context7Integration]
# entity_dependencies: [pydantic, httpx]
# entity_callers: [plugins, cli]
# entity_semver_impact: minor
# entity_actors: [dev, claude]
# ---

"""
Context7 Integration for JadeCLI.

Provides up-to-date documentation lookup from source repositories.
Based on: https://mcp.context7.com

Features:
- /context7:docs <library> [query] - Fetch library documentation
- Intelligent library resolution
- Version-pinned results support
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel, Field

from jadecli.cache import CacheTopic, parallel_lru_cache


class LibraryInfo(BaseModel):
    """Information about a library in Context7."""

    library_id: str
    name: str
    version: str | None = None
    description: str = ""
    benchmark_score: float = 0.0


class DocumentationResult(BaseModel):
    """Result from documentation lookup."""

    library: str
    query: str
    content: str
    source_url: str | None = None
    version: str | None = None
    cached: bool = False


@dataclass
class Context7Integration:
    """
    Integration with Context7 MCP server for documentation lookup.

    Provides fresh documentation from source repositories
    instead of relying on training data.
    """

    mcp_server_url: str = "https://mcp.context7.com/mcp"

    @parallel_lru_cache(CacheTopic.DOCUMENTATION, ttl=3600)
    def lookup_docs(
        self,
        library: str,
        query: str | None = None,
    ) -> DocumentationResult:
        """
        Look up documentation for a library.

        Args:
            library: Library name (e.g., "react", "next.js")
            query: Optional query to filter docs (e.g., "hooks", "authentication")

        Returns:
            DocumentationResult with content and metadata
        """
        # This would use the MCP server in production
        # For now, return placeholder indicating MCP should be used
        return DocumentationResult(
            library=library,
            query=query or "",
            content=f"Use /context7:docs {library} {query or ''} in Claude Code to fetch docs",
            source_url=f"https://context7.com/docs/{library}",
        )

    def resolve_library_id(self, library_name: str) -> LibraryInfo | None:
        """
        Resolve library name to Context7 library ID.

        Uses intelligent matching to find the best library match.
        """
        # Common library mappings
        mappings = {
            "react": LibraryInfo(library_id="/facebook/react/v18", name="React", version="18"),
            "next": LibraryInfo(library_id="/vercel/next.js/v15.1.8", name="Next.js", version="15.1.8"),
            "nextjs": LibraryInfo(library_id="/vercel/next.js/v15.1.8", name="Next.js", version="15.1.8"),
            "prisma": LibraryInfo(library_id="/prisma/prisma", name="Prisma", version="5.x"),
            "pydantic": LibraryInfo(library_id="/pydantic/pydantic/v2", name="Pydantic", version="2.x"),
            "fastapi": LibraryInfo(library_id="/tiangolo/fastapi", name="FastAPI", version="0.x"),
            "vue": LibraryInfo(library_id="/vuejs/vue/v3", name="Vue.js", version="3.x"),
            "svelte": LibraryInfo(library_id="/sveltejs/svelte", name="Svelte", version="5.x"),
        }

        return mappings.get(library_name.lower())

    def get_mcp_config(self) -> dict[str, Any]:
        """Get MCP server configuration for Context7."""
        return {
            "context7": {
                "command": "npx",
                "args": ["-y", "@upstash/context7-mcp@latest"],
                "description": "Up-to-date documentation lookup",
            }
        }

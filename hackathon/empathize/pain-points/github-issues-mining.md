# Pain Mining — GitHub Issues

## Agent / MCP / Memory Issues
- PraisonAI #5795: Tool/MCP concurrency silently serialized (healthy tools time out in queue); default session store rewrites whole archive on every message. (2026-10-13)
- deepagents #5528: MCP tool-search/deferred-loading design — 178 tools = 92,690 prompt tokens (61.8% of 150k window) on Claude; 2.1x tokenizer penalty; 2 servers account for 84% of bound tools. (2026-08-15)
- cloudflare/agents #1938: Think repeatedly compiles large MCP tool catalogs into Zod schemas and exceeds Durable Object memory limits (>300 tools, >300MB, GC thrashing). (2026-07-14)
- agno #7691 (discussion): Performance concerns with AgentOS (Team Delegation + Skills + MCP Tools) — standalone agents seconds, team delegation 2-4 minutes; sub-team routing introduces higher latency. (2026-04-27)
- openai/codex #23749: Memory leak when running multiple agents — 1.7GB → 14GB in ~2 min; hard restart required. (2026-05-20)
- openai/codex #44308: Agent Plugin MCP tools silently hidden after global schema budget exhausted — Mixpanel 64 tools → 0 exposed, no warning. (2026-09-09)
- github/copilot-cli #5195: Selecting custom agent disables deferred MCP tool loading from 2nd model call — 26.9k tokens added every request. (2026-10-19)
- NousResearch/hermes-agent #84772: MCP tools missing from main tool dispatch after lazy load — callable only via tool_call. (2026-08-12)
- langflow #14194: MCP Tools connected to Agent's tools input rebuilds tool list every step — deepcopy per invocation makes TTL cache unreachable. (2026-07-21)
- can1357/oh-my-pi #8003: Long-running sessions leak every completed task subagent's AgentSession — 20h session grew to 29GB footprint. (2026-08-08)

## Key GitHub Themes
1. MCP tool bloat: token cost, memory, deferred-loading bugs, silent omission.
2. MCP concurrency/serialization: queue wait counts against timeout; per-server serialization.
3. Memory leaks in multi-agent long-running sessions.
4. State/caching invalidation in agent tool paths (deepcopy breaking TTL).
5. Silent failures: no warnings when tools omitted or hidden.
6. Latency amplification in multi-agent delegation chains.

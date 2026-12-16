# Smell Reference Catalog

## Architectural Anti-Patterns
- **Big Ball of Mud / Missing Architecture:** no clear boundaries; SQL/HTTP/UI/domain mixed together; global mutable state.
- **Violated Layer Boundaries:** domain/core importing outer frameworks or DB/HTTP adapters.
- **Distributed Monolith:** separately deployed services sharing a DB or requiring lockstep deploys.
- **Anemic Domain Model / Data Class:** passive structs with logic scattered in external services.
- **Over-Layered / Over-Abstraction / Speculative Generality / Futuristic Architecture:** pass-through tiers, single-implementation interfaces/factories, unused extension hooks built "just in case".
- **Vertical Slice Contamination:** feature slices reaching directly into each other's internals instead of explicit interfaces/events.

## Coupling & Cohesion
- **Circular Dependencies:** mutual imports across modules.
- **Content / Common Coupling:** reaching into another module's private state or mutating globals/singletons.
- **Stamp Coupling / Data Clumps:** passing oversized DTOs when 1–2 fields suffice, or repeating the same 3+ fields across signatures.
- **Shotgun Surgery vs. Divergent Change:** one logical change touches 5+ unrelated files vs. one file mutating for multiple unrelated reasons.
- **Feature Envy / Inappropriate Intimacy:** method uses foreign object's data more than its own.
- **Message Chains / Middle Man:** long `a.b().c().d()` navigation vs. classes that only forward calls.

## Code, Testing & Complexity
- **Code:** Long Method, Long Parameter List (>4 or flag args), Duplicated Knowledge (not coincidental syntax), Primitive Obsession, Magic Literals, Dead Code, Arrow Deep Nesting (>3 levels), Temporary Field, Comments as Deodorant.
- **OO Abusers:** Repeated Type Switches, Refused Bequest, Alternative Classes with Different Interfaces, Incomplete Library Class.
- **Testing:** No seam tests, Test-Implementation Coupling (breaks on behavior-preserving refactor), Test Environment Flakiness.
- **Complexity (Measure First):** Nested Loops ($O(n^2)+$), N+1 Query in loop, Repeated Linear Scan (`includes`/`find` in loop instead of `Set`/`Map`), Sort-in-Loop, Render-Path Recompute, Wrong Data Structure. *(Ignore cold startup paths or tiny $N$ unless measured.)*

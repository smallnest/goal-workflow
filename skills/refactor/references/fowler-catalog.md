# Fowler Smell → Technique Quick Lookup

| Smell | Signals | Primary Refactorings |
|---|---|---|
| **Long Method** | Mixed abstraction levels, hard to name | Extract Method, Replace Temp with Query, Replace Method with Method Object |
| **Large Class / Divergent Change** | Multiple independent reasons to change | Extract Class, Extract Subclass |
| **Long Parameter List / Data Clumps** | >3–4 params or recurring field group | Introduce Parameter Object, Preserve Whole Object |
| **Primitive Obsession** | Raw strings/ints for domain concepts | Replace Data Value with Object / Branded Type / Enum |
| **Repeated Type Switches** | Same switch/if-cascade on type code | Replace Conditional with Polymorphism, Lookup Map/Strategy |
| **Temporary Field** | Fields only valid during one mode/flow | Extract Class, Introduce Null Object |
| **Refused Bequest** | Subclass ignores/throws on inherited API | Replace Inheritance with Delegation, Push Down |
| **Shotgun Surgery** | One change requires editing 5+ files | Move Method, Move Field, Inline Class |
| **Feature Envy / Inappropriate Intimacy** | Reaches into foreign data constantly | Move Method/Field, Hide Delegate |
| **Message Chains / Middle Man** | `a.b().c().d()` vs. pure pass-through | Hide Delegate vs. Remove Middle Man / Inline Method |
| **Deep Nesting** | Arrow-shaped nested conditionals | Replace Nested Conditional with Guard Clauses, Decompose Conditional |
| **Speculative Generality / Lazy Class** | Unused hooks, 1-impl interfaces | Inline Class, Collapse Hierarchy, Remove Parameter |
| **Duplicated Knowledge** | Same business rule in 2+ places | Extract Method/Function, Pull Up, Template Method |
| **Mixed Query & Modifier** | Mutates state while returning value | Separate Query from Modifier |

# Spec Unslop Guide

Apply both passes to every generated SPEC before presenting it to the user. Keep technical specs dry, concrete, and shaped so a tired engineer understands every contract on the first read.

## 1. Architectural and Content Slop (Delete or Encode)

- **Delete restatements:** strip sentences that merely repeat the PRD, narrate existing code, or restate rules the compiler or linter already enforces.
- **Encode constraints in shapes:** represent valid states, ownership, and failure codes as types, schemas, enums, and transition tables instead of explaining them twice in prose.
- **Cut speculative abstractions:** remove single-caller wrappers, unused extension hooks, premature configuration flags, and defensive null or type checks on trusted internal paths.
- **Delete generic prose:** cut any sentence that could appear unchanged in another project's spec (for example, *"provides a clean, maintainable foundation"*).
- **Replace adjectives with mechanisms:** turn *"handles errors gracefully"* or *"schema changes can cause issues"* into exact error codes, actors, limits, or failure consequences (for example, *"column rename fails the migration unless expanded first"*).
- **Reject strawman alternatives:** every entry in `Rationale` must be a plausible engineering option declined for a specific cost, latency, coupling, or operational trade-off.

## 2. Prose and Formatting Slop (Rewrite)

- **Ban AI vocabulary:** cut `delve`, `crucial`, `pivotal`, `enhance`, `foster`, `showcase`, `underscore`, `vibrant`, `robust`, `seamless`, `comprehensive`, `leverage`, `utilize`, `serves as`, `stands as`, `boasts`, and `features` (as a verb). Use plain words (`use`, `is`, `has`).
- **Ban abstract metaphor nouns:** cut `substrate`, `wedge`, `vector`, `nexus`, `paradigm`, `flywheel`, `north star`, and personified code. Name the concrete component, boundary, or type.
- **Cut filler and boilerplate:** remove trailing `-ing` clauses that add no fact (`"ensuring reliability..."`), `"not just X, but Y"`, `"in order to"` (write `"to"`), `"it is important to note that"`, forced threes, decorative emojis, chatbot openers/closers, and generic concluding summaries.
- **Keep one name per concept:** match `GLOSSARY.md` across every section so the same entity never drifts across two or three synonyms.
- **Use active voice and short sentences:** name which module or actor performs each step, keep one idea per sentence, and split sentences readers must reread.
- **Anchor pronouns:** make every `"it"`, `"this"`, and `"they"` point to one specific noun. Never start a sentence with bare `"This"` or `"Which"` referring to an entire prior clause.
- **Keep punctuation clean:** use periods and commas instead of em dashes or mid-sentence connector colons, use straight quotes, avoid bold-label restatements (`**Caching:** Caching improves...`), and write headings in sentence case.

# PRD Unslop Guide

Apply both passes to every generated PRD before presenting it to the user. Keep requirements concrete, user-centered, and unambiguous on the first read.

## 1. Requirements and Content Slop (Delete or Tighten)

- **Cut vanity goals:** replace *"improve UX"*, *"streamline workflows"*, or *"boost engagement"* with measurable or observable outcomes and thresholds.
- **Cut filler user stories and verbatim echoes:** delete generic stories (*"As a user, I want an intuitive UI..."*) and stop repeating User Stories word-for-word in Functional Requirements (stories state user value and ACs; FRs state atomic rules and edge contracts).
- **Rewrite vague ACs:** turn *"handles errors properly"*, *"works fast"*, or *"validates input"* into concrete inputs, conditions, and observable UI, API, or CLI results.
- **Strip implementation leakage:** keep specific libraries, caches, hooks, and source file paths out of the PRD (those belong in `/spec`).
- **Cut strawman Non-Goals:** instead of obvious absurdities (*"Not building a mobile OS"*), list tempting adjacent features explicitly cut from v1.
- **Delete generic prose:** cut motivational intros, empty section placeholders, generic closing summaries, and any sentence that could sit unchanged in another product's PRD.

## 2. Prose and Formatting Slop (Rewrite)

- **Ban AI vocabulary:** cut `delve`, `crucial`, `pivotal`, `enhance`, `foster`, `showcase`, `underscore`, `vibrant`, `robust`, `seamless`, `comprehensive`, `leverage`, `utilize`, `empower`, `streamline`, `serves as`, `stands as`, and `boasts`. Use plain words (`use`, `is`, `has`).
- **Ban abstract metaphor nouns:** cut `paradigm`, `flywheel`, `north star`, `landscape`, `ecosystem`, `substrate`, and `wedge`. Name the concrete workflow, actor, or rule.
- **Cut filler and boilerplate:** remove trailing `-ing` phrases that add no fact (`"empowering users and ensuring smooth adoption..."`), `"not just X, but Y"`, `"in order to"` (write `"to"`), `"it is important to note that"`, forced threes, decorative emojis inside the saved PRD, and chatbot openers or closers.
- **Keep one name per concept:** match `GLOSSARY.md` across every section so one entity never drifts across synonyms (for example, `task`, `ticket`, and `item`).
- **Use active voice and short sentences:** name the actor for each action, keep one idea per sentence, and split sentences readers must reread.
- **Anchor pronouns and punctuation:** make `"it"`, `"this"`, and `"they"` point to one clear noun (never bare `"This"` or `"Which"` referring to a whole clause). Use periods and commas instead of em dashes or mid-sentence connector colons, use straight quotes, avoid bold-label restatements, and write headings in sentence case.

# Offline Simplified Technical English Rules

Use this local checklist when the upstream ASD-STE100 skill cannot be fetched.

## Core Rules

1. **Keep sentences short.** Write at most 25 words per sentence in descriptive prose and at most 20 words in procedural steps.
2. **Use active voice and name the actor.** State who performs each action.
3. **Give one action per step.** Split multi-step instructions into separate numbered lines.
4. **Use one term per concept.** Do not alternate synonyms for the same component, status, or artifact.
5. **State requirements directly.** Use present tense or `must`. Avoid vague hedge words: `should`, `might`, `could`, `etc.`, `utilize`, `leverage`, `simply`, `just`, `obviously`, `basically`, `various`, `several`.
6. **Keep technical tokens intact.** Wrap file paths, commands, flags, and identifiers in inline code spans so readers and linters distinguish prose from code.
7. **Separate facts from expectations.** In test reports and evidence, state observed outputs separately from expected results.

## Pre-Submission Checklist

- Every sentence outside code blocks has 25 words or fewer.
- No vague hedge words appear in prose or table cells.
- Tabular spec sections (`Requirements`, `Acceptance Criteria`, `Verification Strategy`, `Completion Evidence`) use standard GitHub Flavored Markdown tables.
- Commands, identifiers, links, and sanitized evidence remain exact.

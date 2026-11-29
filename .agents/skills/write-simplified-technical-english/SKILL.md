---
name: write-simplified-technical-english
description: Write or revise technical documents in Simplified Technical English. Use for procedures, plans, test reports, and other technical prose that readers must act on or verify.
---

# Write Simplified Technical English

Start with the reader's task. For a procedure, identify who acts, under what conditions, and in what order. For a report, identify what the evidence shows and what remains unknown. Follow the required document template.

## Choose words with one clear meaning

- Use the same term for the same thing throughout the document. If the product calls an item a *job*, use *job* each time.
- Prefer a familiar verb. Write “inspect the file” for “perform an inspection of the file.”
- Keep a technical term when a simpler word would lose precision. Define it on first use if the reader needs the definition.
- Name the actor when you know it. If a sentence mentions both a client and a server, repeat the name when “it” could refer to either one.

## Write instructions and explanations

- Start a step with a direct verb. Give one action per step. Use a numbered list when the order matters.
- Put each condition before the action it controls. If a condition applies to several steps, introduce those steps as a group.
- Give each sentence one main idea. Aim for 20 words or fewer in instructions and 25 or fewer in descriptions. Keep a qualifier with the statement it limits, even when the sentence needs more words.
- State requirements, permissions, and possibilities precisely. Keep words such as “must,” “may,” and “only” when they affect the meaning. Preserve exceptions, negation, quantities, units, and boundaries such as “at least.”
- Use the present tense for known behavior. In a plan, state the intended change and its acceptance condition. In a report, use the past tense for actions and results that someone observed.

## Keep the document accurate

Edit the prose around commands, identifiers, paths, URLs, quoted messages, and captured output. Preserve those literals and the document's required headings, status values, and links. Follow the source workflow's redaction rules before you include evidence.

Compare the draft with the source. Can the reader tell which action is required and when? Does each result name what was tested? If the source leaves the actor or cause unknown, preserve that uncertainty. During a review-only task, report the ambiguity and a suggested edit.

| Use | Source | Rewrite |
|---|---|---|
| Plan instruction | A retry by the worker is mandatory only in the event that the server returns `503`, and must take place after a delay of at least 5 seconds. | If the server returns `503`, the worker must wait at least 5 seconds before it retries. Only this response requires a retry. |
| Test report | During the local test, a response of `204` was received by the client, with no corresponding test having been conducted against staging. | In the local test, the client received `204`. The test did not cover staging. |

This guidance draws on the [ASD-STE100 example skill](https://github.com/danyuchn/asd-ste100-skill). For a formal conformance assessment, use the applicable edition of the [ASD-STE100 specification](https://www.asd-ste100.org/) and its dictionary.

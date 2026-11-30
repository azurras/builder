# Review Mode

Identify the plan, its format and the inspected revision. Run [validate mode](validation.md). Review the content against the request, the repository and the proposed status.

In the dev loop, review a draft that another author prepared. Return findings to the author for correction. Review the revised draft after each correction. Use the [independent review procedure](../../deliver-change/references/coordination.md#independent-review) for the handoff and verdict.

## Review Contract

1. Read Overview and Problem. Can a reader identify the affected user, the current behavior and evidence for the problem?
2. Compare Goals, Non Goals and Requirements with the request. Trace each goal to an observable `AC-N`. Check that the plan identifies the authorized completion boundary.
3. Follow the Design through its callers. Check the reasons for each material choice in Decisions. Identify any open question or unsupported assumption that could invalidate a task.
4. Compare Expected Changes with Tasks Instructions. Inspect each task's files, symbols, dependencies and steps at the stated revision. Check the five Before-Edit Brief fields for code changes. Check the required skill line before code edits.
5. For each requirement, ask which result would expose a failure. Check the native test, the input and the expected result. For an application, require a local candidate run and a published test report before PR creation, including a draft. Require affected reruns after runtime changes.
6. For work without a runnable application, check the concrete reason and native checks in Verification. For a spoke, check the standalone `**Runtime proof not applicable:** <reason>` line.
7. Read Risks and Rollback or Recovery. Check that the implementer can recognize a partial failure and verify recovery.
8. For work in progress, compare the actual changes with the current plan. Check that Implementation Notes explain material differences, their reasons and effects. A change of scope needs its decision source.
9. For a complete plan, compare every result in Outcome with its linked evidence. Check that the publication or deployment record supports the stated delivery boundary.

Use each older plan's original section names and contract. For a literal Code Edit block, compare the target and code with the inspected revision. A change to the checkout can require new inspection. Missing evidence or an unresolved decision that controls execution prevents a ready verdict.

## Outcome

Lead with blockers. For each finding, name the affected heading or task, the evidence and the smallest correction. Report a presentation issue as a warning if the meaning remains clear. Use the [presentation guidance](plan.md#presentation).

Finish with `ready` or `not ready`. For a ready plan, identify the revision you reviewed and any accepted risk. A review-only request ends with the findings.

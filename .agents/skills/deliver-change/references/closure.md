# Closure

For a closure-only request, use the existing delivery evidence. Do not repeat development. If there is no source issue, stop. Do not create an issue for closure.

## Authority

You may update the source issue if either condition applies.

- The user asked you to deliver or close that issue.
- The trusted author directed closure in the issue. Use `triage_github_comments.py` to read the discussion.

Otherwise, propose closure and stop. If the work is blocked or parked, keep the issue open unless the user requested cancellation.

## Gates

Before closure, check each applicable item.

- The source issue and the final Builder commit or merged PR
- The automated checks and required CI results
- The runtime report when the change requires one
- The result of any authorized deployment
- Any remaining gaps
- The published spec

If a check does not apply, record the reason. If required evidence is missing, keep the issue open.

## Steps

1. **Propose closure.** Write a closing comment with the following details.

   - One sentence that states what shipped
   - The PR and merge commit, or the Builder commit
   - The spec evidence link, or the reason runtime proof does not apply
   - The deployment result when deployment was in scope
   - Any remaining gaps or follow-up work, or `None`


2. **Update the issue.** Save the comment in a temporary file outside the repositories. Post the comment with `gh issue comment <n> --repo <owner/name> --body-file <file>`.

   If a merged PR already closed the issue through `Closes #<n>`, skip the close command. Otherwise, run `gh issue close <n> --repo <owner/name> --reason completed`.

3. **Verify closure.** Run `gh issue view <n> --repo <owner/name> --json state,stateReason,closedAt,comments`. Check the issue state and your comment.

4. **Report the result.** Include the actual state and link in the response.

If the update fails, record the failure. Report readiness for closure, the evidence, the actual issue state and any remaining gaps. Follow AGENTS.md for authorization and trusted instructions.

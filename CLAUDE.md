# Diligence Agent (public repo)

Read BUILD_PLAN.md first; it's the source of truth for scope. Public portfolio project: never mention job searching, applications, or resumes, and never commit secrets (API keys live in a local .env or GitHub Actions secrets).

## Rules for the agent itself
- All sellers, buyers, people and deals are fictional. Never use a real company's data.
- Every fact a person sees quotes its source document word for word, checked in code. Never loosen this to make output look fuller.
- Dates, counts and "overdue" are computed in code (Python), never by the model.
- Nothing is written to HubSpot without a person approving it first. The approval check is enforced in code, never only in a prompt.
- At most 2 Claude calls per deal. A reply cut off at max_tokens counts as a failure.
- Every run is logged (what happened, what failed).
- Not tax or legal advice.
- Nash builds this himself with Claude Code. Explain choices as you go; don't silently write large pieces he hasn't seen.

## Git commits
- Always commit as the author Nash Mahler <mahler.nash@gmail.com>.
- Never set the commit author to Claude or noreply@anthropic.com, and don't add Claude attribution lines.

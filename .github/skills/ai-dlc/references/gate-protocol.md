# AI-DLC Gate Protocol

## Gate Types

| Gate | When | What Human Decides |
|------|------|--------------------|
| **Intent Gate** | After capturing intent | Is this what I want to build? |
| **Story Gate** | After elaborating stories | Are these the right requirements? |
| **Design Gate** | After domain/logical design | Is the architecture sound? |
| **Bolt Gate** | After each bolt completes | Is this code correct and acceptable? |
| **Unit Gate** | After all bolts in a unit | Is this unit complete and tested? |
| **Discovery Gate** | After environment probing | Are these findings accurate? |
| **Deploy Gate** | After deployment | Is the system accessible and working? |
| **Operations Gate** | After observability setup | Is monitoring sufficient? |

## Gate Presentation Format

When presenting a gate, always include:

1. **What was done** — Brief summary of changes
2. **What was produced** — List of files created/modified
3. **Verification results** — Build output, test results, probe responses
4. **What's next** — Preview of the next step
5. **The ask** — Explicit "Do you approve?" or "Any changes needed?"

## Human Response Options

| Response | Meaning | AI Action |
|----------|---------|-----------|
| ✅ "yes" / "approved" / "looks good" | Proceed | Move to next bolt/step |
| 🔄 "change X" / "but also add Y" | Revise | Adjust and re-present |
| ❌ "no" / "wrong approach" | Reject | Propose alternative |
| ❓ "why?" / "explain" | Clarify | Provide rationale, then re-ask |
| 🔍 "show me" | Inspect | Display the actual code/config |

## Anti-Patterns

- **Steamrolling**: Completing multiple bolts without stopping for approval
- **Rubber-stamping**: Presenting gates too fast for meaningful review
- **Hiding complexity**: Glossing over design decisions in the gate summary
- **Skipping verification**: Presenting code without running build/tests first
- **Assuming approval**: Treating silence as a "yes"

Type: ticket
Status: closed
Parent: 20
Labels: bug, ready-for-agent

# Keep the store when a write is interrupted

## Context
Incident #20: an interrupted `pantry add` left an empty store. This is expedite work, and it starts from a failing regression test made from the reproduction.

## Acceptance criteria
- [x] When `pantry add` is interrupted during its write, the store keeps every item it held before.

## Verify end to end
Interrupt `pantry add rice 1kg` during the write, then `pantry list` prints the items it printed before.

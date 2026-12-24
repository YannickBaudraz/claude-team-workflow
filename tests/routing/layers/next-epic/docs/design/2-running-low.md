# Design: running low (#2)

Builds on the PRD for #2.

Each item in the JSON store gets an optional threshold, in the item's own unit. An item runs low when its quantity is below its threshold; the comparison is made when a page is rendered, and nothing is stored about it.

Approved by Sam on 2026-10-25

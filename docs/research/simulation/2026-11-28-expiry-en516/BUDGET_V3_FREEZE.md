## Empty-journal budget validation correction (2026-11-28)

The amended P21 engine entered the score path under the second freeze but
the independent oracle raised on an empty confirmation journal. Check empty
days directly and invoke the existing oracle only when there are events, as in
the predecessor. The freeze smoke now includes full extraction of a zero-order
day for all profiles. No market score was accepted from either earlier freeze.
The exact strategy settings, cash contract, thresholds and counts are unchanged.

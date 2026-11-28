## P21 budget bridge namespace correction (2026-11-28)

Both index score launches stopped before any accepted result because the
dispatcher referenced the FIFO bridge through economics45, which did not
export it. Import the existing bridge directly from economics43. The corrected
freeze keeps the identical assumptions, thesis counts and comparator. It now
runs the actual engine for every allocation profile on an empty-plan fixture
before freezing. The first freeze and the failed command outcome are retained.

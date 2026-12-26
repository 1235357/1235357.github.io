# From a question to a project

## Problem

A visitor following a résumé link needs to tell what the author contributed and where to inspect it. The map gave the central stars names, but a field filter picked a different planet. A visitor checking a PDF could take a link back to an unrelated case. A scroll wheel could keep consuming input when the map had already reached its zoom limit.

## Technical plan

Each core star presents an action. Trace a stalled command, inspect a design or check a source. The same graph supplies the path, inspector and links. The local models path shares the agent star. Research opens a specific video project. Selecting a skill pauses the automatic tour and fits the map. A filter hides other labels until the visitor points to a project.

The inspector shows the example and the next action first. A native disclosure holds the explanation, so connected projects remain nearby. Each lab links to its own case and map position. The main portfolio keeps stable case links, keyboard controls and direct project links for visitors who skip the animation.

## Alternatives considered

A separate full-screen viewer would add a navigation step between a question and its demo. A second set of star buttons would duplicate the existing filters. Reusing the filters preserves a single keyboard route. Native browser zoom stays available. Only an unmodified vertical wheel movement that can change the scale belongs to the map.

## Verification plan

1. Generate the graph with `python -B build_universe_graph.py`, then run `python -B build.py --public`. Check the rendered home, each lab and its related case.
2. Run `python -B -m unittest discover -p "test_*.py"` and `npm test --prefix browser-rag`. The interaction tests cover wheel direction, zoom limits, modified input and fitting after a pan. The page tests check published anchors and demo destinations.
3. On a narrow screen and on desktop, select each star and follow a step. Try the same path by keyboard with reduced motion. Zoom in, drag, fit, then continue scrolling at a zoom limit. Confirm that the page moves. Follow a lab back to the matching node and inspect an unrelated project.
4. Treat generated pages and script checks as separate from visible browser behavior. External demos have their own navigation and release cycles. A link here cannot verify a separate deployment.

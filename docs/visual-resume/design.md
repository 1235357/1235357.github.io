# Problem

Someone opening a résumé link wants to know what Tony built and see it work. The old homepage offers two menus before it shows any work. A map that points every project at the same library cannot explain what two projects have in common. Let visitors try one change, see its effect, then follow it to the relevant chapter.

## Technical plan

Build the two experiences in separate repositories. The new homepage offers four choices in a labelled orbit beside one working example. On phones use a compact two-by-two selector with the same links. Keep Tony’s internship and education in a separate short strip. Preserve real ownership, release and source links. A simulation must say so. No login, device access or network requests for the examples.

Each selection has a project slug, short first-person role, chapter ID and two meaningful neighbours generated from undirected labelled edges. A link selects a project by hash. Back and Forward restore it. Show the reverse links in the project brief and the matched chapter. Missing targets fail the build. Plain anchors, a static first example and a list of case links work without script. The independent handbook publishes notes/index.html. Six sections, outline, search and a last-read marker belong to the book. A keyword previews its target. The inverse edge leads to a highlighted mention. No quizzes, scoring or required actions. Old entry points retain fragments, queries and a plain link on redirects. Existing project, lab, image, legal and paper URLs stay valid. Keep the chapter filenames under agent-delivery-handbook/notes/. Rewrite relative references to shared assets. The book is self-hosted on Pages. No hosted service or private vault export.

## Alternatives considered

An animated 51-node graph competes with the examples and makes targets move. A single scrolling portfolio repeats the catalogue. Making each chapter an external link before a destination exists breaks shared links. Avoid all three.

## Implementation plan

Add visual_resume.py, independent CSS and a local script. Generate the final site in build.py after the article compiler and before validation. Preserve the source compiler for isolated testing. Add delivery tests for projects, mirrored links, old fragments, chapter destinations, subscriber-free examples, privacy, navigation and mobile. Review actual pixels and exercise switches and browser history. Keep the existing manifest and release checks. Accent hues and spacing may change after visual review. Use Excalidraw scenes for the orbit and four short diagrams. Retain attribution, technical reference figures and original paper exhibits. A new project may replace one in the same category only when a reader can test a clearer contribution.
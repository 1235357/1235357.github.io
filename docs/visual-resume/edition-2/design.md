# Problem

A visitor opening a work sample should see what the author built and what changed for the person using it. Several pages begin with system names, proof limits and long tables. A reader who wants the details should be able to follow a word to its source and return to the sentence. The current map moves too quickly to read the labels.

# Technical plan

Keep two independent static sites. The portfolio opens on four working examples and a slow, hand-drawn orbital illustration. Use seconds for the shared animation clock. Increase orbital periods at least fourfold and keep the pause button, reduced motion, zoom, drag, focus, text links, chapter ids and local interaction states. Show sketch lines, directional strokes, hand hatching and legible, upright labels. Make a selected object unambiguous. No new external scripts or fonts. Give each of 15 existing project pages a short human opening, a concrete picture or comparison and a path to implementation details. Keep dates, author roles, all public destinations, reference figures and fragment targets. Do not market simulations as deployments. The self-hosted book has 51 notes. Begin with the event, report or finding a reader can picture, then a decision with a consequence. Write direct conversational English. Each opening links an actual phrase to at least one relevant chapter. Put the quotation context in the incoming preview. Keep measurements and their scope together. Keep the author distinct from teammates. No quizzes or required interactions. No private imports.

# Alternatives considered

A global replacement of words such as “only” changes the meaning of some results. A second fixed overlay can hide text or interfere with keyboard reading. Replacing all older diagrams with new illustrations would discard original paper figures and break shared URLs. Instead use deliberate edits, short optional detail sections and preserve original source material.

# Implementation plan

Edit visual_resume.py, publish_resume.py, showcase/sky.js and styles in the site, keep the published contract separate from the legacy source compiler and test the final artifact. Edit individual notes, contents, reader.js, desk.css, network.py in the book. Rebuild note graph before synchronizing the home map. Capture desktop and 390px views. Verify URLs, incoming targets, keyboard focus, pause, zoom, small-screen labels, and role attribution. Re-run both test suites, inspect visible results, and verify both deployments. Minor color, text and type choices are open. A change in case ownership, missing citation or broken direct link blocks release.

# Presentation source

The 8 slides, as published to the Claude Artifact deck.

`project/deck.json` is the manifest (slide order and sections), `project/deck.css` the
shared stylesheet, and `project/slides/*.html` one file per slide. Speaker notes are the
`<aside>` block at the end of each slide file.

Palette and typography are taken from the team's PowerPoint template: theme colours
dk2 #0E2841, lt2 #E8E8E8, accent1 #A8BABF, accent2 #C16A38, accent4 #DAC68B, with Inter
substituted for Neue Haas Grotesk Text Pro. Canvas is 1920x1080.

The three `/_blob/` image references are matplotlib figures hosted in the Artifact's asset
store; the same figures are in `../figures/` (fig2_qubo_mapping, fig1_tunneling,
fig4_redock_funnel). The cover, problem and hardware slides use inline SVG illustrations.

Slide order: cover, problem, approach, quantum-case, validation, results, hardware, roadmap.
Spend the most time on **validation** - the 0.49 A redocking control is what makes every
other number in the deck credible.

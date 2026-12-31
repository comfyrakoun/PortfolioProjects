# Project Forge — three-wheel project generator

A self-contained HTML program with **100 subjects × 100 actions × 100 technical twists = 1,000,000 raw ordered combinations**. Select a promising combination and build it using original code and synthetic data. Three independently timed wheels stop in sequence; the selected labels are revealed underneath. The third wheel changes the technical approach.

Download [index.html](index.html) and open it in Chrome, Firefox, Edge or another modern browser. No network, external library, API key or installation required.

- **Spin all:** produces a fresh random seed and a deterministic triple.
- **Replay:** enter the same seed to reproduce the same result under catalog v1. The saved brief records a stable three-part ID and version. Individual controls can select or reroll one dimension without changing the others; those briefs are marked manual/mixed.
- **Save brief:** exports a plain-text build proposal, method, minimum viable project, evaluation and demo idea. Copy works when browser clipboard permissions allow; otherwise a selectable field is displayed.
- **Accessibility:** native selectors and keyboard-operable buttons; reduced-motion preferences disable the spin animation. Each wheel has 100 slices, with major numeric markers rather than overlapping text.

### How it works

`hashSeed` hashes a seed to a 32-bit state. `rng` makes reproducible pseudorandom samples. `roll` chooses one index from each catalog before the visual animation; the animation never changes the selected result. The wedge width is 3.6°. A selected index has target angle `-(index + 0.5) * 3.6°` modulo 360°, plus whole turns. `rotationTarget` computes forward motion to that angle. The three independent durations produce staggered stops (1.25, 1.85, 2.45 seconds). A saved result is a catalog ID plus seed, not a screenshot.

For a curated, reproducible sample, enter seed `creative-lab-124689` and select Replay. It yields **Autonomous racecar · Optimize · Small machine-learning model**, implemented in [Racecar Learner](../racecar-learner/). This is a deliberately selected demonstration seed, not a claim that a random draw produced the desired project.

### Verification

Run `node test.cjs`. The executable checks all 1,000,000 triples for complete briefs; uniqueness follows from 100 unique delimiter-free IDs in each dimension. It also verifies 1,000 deterministic seed comparisons, 400 stop-angle cases, and five invalid-index cases. A browser smoke check verified 100 choices per selector, spin results, and same-seed replay. Clipboard/download/native mobile browser behavior has not been independently verified; the program contains standard browser-local implementations. Reproduce on your own device.

The catalog provides brainstorming prompts, not automatic generated programs. Some combinations will need human scoping; do not interpret them as guaranteed sensible or equally valuable. AI-assisted original educational code.

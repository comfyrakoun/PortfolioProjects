# Creative Lab

A collection of playful, original programming experiments motivated by curiosity: make a virtual object act, learn or reveal something unexpected.

| Build | What it does | Run |
|---|---|---|
| [Project Forge](project-wheel/) | Spin a subject, action and technical twist (100 entries each). Generates a reproducible build brief and suggested evaluation. | Download `project-wheel/index.html`, open in a browser. |
| [Racecar Learner](racecar-learner/) | Train a small supervised steering model on synthetic data, watch real training progress, then compare it to a no-steering baseline on two fixed or seeded randomized virtual courses. | Download `racecar-learner/index.html`, open in a browser. |

Download the repository as a ZIP to keep relative links working; either HTML file also runs independently. No backend, API key, install, webcam or network request required. All code and simulated data here are original AI-assisted educational demonstrations, not production-grade software, employer work, or proof of independent coding mastery. The generated challenges are ideas: a million raw combinations do not mean a million useful, completed programs. Select a viable combination, specify an acceptance test, build one focused prototype and verify the result.

## Tests

From the repository root:

```bash
node creative-lab/project-wheel/test.cjs
node creative-lab/racecar-learner/test.cjs
```

Both tests use only built-in Node.js libraries and read the same inline logic that the applications use. Browser checks used a live local preview: all 100 options appeared on each wheel, a random spin and seed replay produced the same brief, and the racecar displayed live training loss, generated a random course, replayed seed 2027 and completed it without retraining while the orange baseline left the lane. The fixed complex course was also tested. Device coverage is limited; responsive CSS is designed for narrow screens but not independently tested on a physical phone.

## How to use this lab

1. Spin the three wheels (or choose a specific item on each).
2. Review the generated challenge and narrow it to a safe, feasible minimum.
3. Build using synthetic or legitimately public data only.
4. Add tests, compare against a baseline, document limitations, and record a short code-and-runtime walkthrough.
5. Rerun each experiment yourself; be prepared to explain the implementation, not just show the output.

See [license and data scope](../LICENSE_SCOPE.md). No proprietary employer information or third-party character, artwork, music or code was needed.

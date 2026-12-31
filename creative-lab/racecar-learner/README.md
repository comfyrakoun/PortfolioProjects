# Racecar Learner — a tiny supervised steering model

Open [index.html](index.html) in a modern browser. Click **Train model** and watch the real 180 gradient-descent epochs, mean-squared training loss and changing weights. Select **Simple curve**, **Complex S-curves**, or click **Randomize track**, then click **Race!**. Enter a track seed and **Replay track** to regenerate exactly the same procedural course. Randomizing changes only the course; it does not retrain the model. The teal car uses a learned steering model; the orange baseline has zero steering. Both start in the same state. The course ends at the finish or when the car leaves the lane. Pause, reset, and retrain with a changed seed.

## What is learned?

We use a simplified two-dimensional open course (y=f(x)). State is forward progress, lateral position and slope. The known synthetic track provides center offset (e=y-f(x)), slope error (s=y'-f'(x)), and centerline curvature term (k=f''(x)). This derivative is a toy coordinate-space approximation, not general vehicle curvature. We generate 1,200 synthetic states and reference actions using a transparent feedback teacher:

```js
function teacher(e,s,k){return k-.22*e-.75*s}
```

Gradient descent learns a linear action model from scaled inputs `[1, e/5, s, k/.2]`, rather than calling the teacher during a race. A separate 300-state dataset comes from a different seed. In the simulator, the model predicts lateral acceleration/slope change per forward distance, clamped for stability. A semi-implicit Euler step updates slope then lateral position. This is supervised imitation learning, **not reinforcement learning**, and not a vehicle steering controller. The learner's goal is to reproduce a known simple control law, not to discover better dynamics.

## Training and track generation

The staged trainer performs three real gradient-descent epochs per UI update. The chart shows observed training MSE on a fixed logarithmic axis; the current epoch and weights are computed, not scripted. The 300-state test MAE appears only after training finishes. For seed 42, MSE fell from 0.51815979 after epoch 1 to 3.0448244e−10 after epoch 180. Staged and batch training produce exactly identical results.

The seeded course generator sums three sine functions with bounded amplitudes, wavelengths and phases, so it creates different hills and S-curves while preserving the toy model's limits. You can reproduce a course from its unsigned 32-bit seed. It is an open forward-progress course, not a closed loop or a general real-road model.

## Seed 42 results

Local Node execution and browser complex-course result matched within displayed rounding. Course coverage is the fraction of forward distance completed by each car; RMSE is over each car's own traveled samples, so differing lengths matter. The intentionally weak zero-steering baseline illustrates the effect of control, not a state-of-the-art comparator.

| Course | Learned coverage | No-steering coverage | Learned center RMSE | No-steering RMSE |
|---|---:|---:|---:|---:|
| Simple curve | 100% | 24.875% | 0.10369 | 2.08615 |
| Complex curves | 100% | 5.25% | 0.10318 | 2.29976 |

A third, previously unseen procedural track (seed 2027) was replayed in the browser without retraining. The learned controller completed 100.0%; the zero-steering baseline completed 23.4% before leaving the lane. In a separate bounded numerical test on 100 generated tracks (seeds 2000–2099), the model trained with seed 42 completed all 100. Maximum learned RMSE was 0.10711. These are toy-domain evaluations; untested tracks, noises and physical systems are not guaranteed.

Held-out action MAE: about 0.00001424 in the toy model's action units. The hand-coded teacher also completes both courses, with essentially the same errors (tested tolerance: absolute RMSE difference < 0.001). No claim the learned model beats its teacher or generalizes to real racecars. The track equations were not used to generate the training labels except through sampled feature ranges and the reference feedback law; the simulator observes the known track derivatives at runtime.

## Run the tests

```bash
node test.cjs
```

Five deterministic training seeds, two fixed courses each, compare learned controller, reference teacher and zero-steering baseline. Tests check 158 derivative sample points (316 finite-difference checks), held-out error, independently seeded samples, course coverage, staged-versus-batch results, monotonically decreasing observed training loss, and 100 deterministic random-track seeds. Browser QA observed a live mid-training epoch, final 180/180 training, randomization and replay seed 2027, then 100.0% learned course coverage versus 23.4% no-steering coverage; the earlier complex-course run was 100.0% versus 5.3%. No real-world actuation, no personal data, no third-party assets. AI-assisted educational experiment.

## Extend it yourself

- Try the [one-variable steering experiment](../../beginner-programming/README.md#2026-12-31-change-one-variable-measure-what-changes): keep the trained model, zero just the track-shape coefficient, and compare error on the same seed.

- Add a third synthetic course and introduce sensor noise; keep it separate from training and tuning.
- Try a simple PID controller, or train using reinforcement learning instead of the teacher; compare against the existing teacher fairly.
- Change forward speed and derive a better physical bicycle model before claiming realistic racecar geometry.
- Explain each feature, why it is scaled, how gradient descent works, and where the model can fail.

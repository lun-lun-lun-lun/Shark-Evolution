# Procedural and physical animation for a rider that responds to its mount's motion

Research notes, 2026-11-08. Scope: springs and dampers, seated-rider balance, impacts and sudden stops, limb IK, layering, active ragdolls, and cost/LOD. These are aimed at a scripted, per-frame procedural rider (no ragdoll in the normal case) on low-end phones at 20–60 fps. Each "Cited Findings" bullet carries its source. Derivations and design suggestions are kept under "Inferences" and labelled as my own.

## 1. Springs and dampers for animation: which formulation, which parameters, and how to stay stable at 20–60 fps

### Takeaway
Use **exact (closed-form) springs** for every rider channel. Daniel Holden's critically damped "spring damper exact" and Ryan Juckett's coefficient form are frame-rate independent and stable at any dt. They also let far riders update at a low rate with a large dt. t3ssel8r's f/ζ/r "second-order dynamics" adds anticipation and overshoot that make motion feel alive, but it is a semi-implicit Euler integrator. At 20–30 fps it goes unstable for stiff (≥3–5 Hz) channels unless k2 is clamped or the step is sub-stepped, and the clamp makes the feel depend on frame rate.

### Cited Findings

#### Dampers (first-order smoothing), Holden "Spring-It-On: The Game Developer's Spring-Roll-Call", dated 04/03/2021 (site uses dd/mm/yyyy)
- The naive damper `x = lerp(x, g, factor)` moves more slowly at low frame rates. Scaling by dt (`lerp(x, g, damping*dt)`) is unstable once `damping*dt > 1`, and one step of 2·dt does not equal two steps of dt — [Holden, Spring-It-On](https://theorangeduck.com/page/spring-roll-call)
- Exact, frame-rate-independent damper: `x = lerp(x, g, 1 - 2^(-dt/halflife))`, equivalently `1 - exp(-(ln2·dt)/halflife)`. Here halflife is the time for the distance to the goal to halve — [Holden](https://theorangeduck.com/page/spring-roll-call)
- Cheap approximation of `exp(-x)`: `fast_negexp(x) = 1/(1 + x + 0.48x² + 0.235x³)` — [Holden](https://theorangeduck.com/page/spring-roll-call)

#### Damped springs (second order)
- Semi-implicit Euler spring (Holden's "bad" version): `v += dt·stiffness·(g − x) + dt·damping·(q − v); x += dt·v`. Here g is the goal position and q the goal velocity. It is unstable for large dt or high stiffness — [Holden](https://theorangeduck.com/page/spring-roll-call)
- Closed forms by regime, keyed on the sign of `s − d²/4` (s = stiffness, d = damping, c = equilibrium):
  - Underdamped: `x_t = j·e^(−y·t)·cos(w·t + p) + c` with `y = d/2`, `w = sqrt(s − d²/4)`, `c = g + d·q/s`.
  - Critically damped: `x_t = (j0 + j1·t)·e^(−y·t) + c` with `j0 = x0 − c`, `j1 = v0 + j0·y`.
  - Overdamped: `x_t = j0·e^(−y0·t) + j1·e^(−y1·t) + c` with `y0,1 = (d ± sqrt(d² − 4s))/2`.
  - [Holden](https://theorangeduck.com/page/spring-roll-call)
- Parameter conversions:
  - `halflife_to_damping(h) = 4·ln2/h` (the article calls the 4 a "fudge factor").
  - `frequency_to_stiffness(f) = (2πf)²`.
  - Damping ratio `r = d/(2·sqrt(s))`, where 1 is critical, below 1 underdamped and above 1 overdamped.
  - The article warns that "frequency" and "halflife" are not exact physical quantities once damping varies.
  - [Holden](https://theorangeduck.com/page/spring-roll-call)
- **Critical spring per-frame update**, Holden's recommended form with the fewest parameters. With `y = d/2`, `j0 = x − c` and `j1 = v + j0·y`:
  - `x = e^(−y·dt)·(j0 + j1·dt) + c`
  - `v = e^(−y·dt)·(v − j1·y·dt)`
  - Variants: the simple spring (goal velocity 0, so c = goal) and the decay spring (goal 0) used for offsets.
  - Exact forms stay stable for very large dt or stiffness and can be evaluated at any future time without stepping.
  - Use `eps ≈ 1e-5` against division by zero.
  - Precomputing `y` and `e^(−y·dt)` for springs that share a halflife and dt gives a large speed-up. The critical and decay variants have no branches.
  - [Holden](https://theorangeduck.com/page/spring-roll-call)
- More of Holden's shapes:
  - The **double spring** chains two simple springs, each with half the halflife, for an S-shaped response.
  - The **timed spring** compensates for tracking lag, which it gives as `halflife/ln2`.
  - A **velocity spring** tracks an intermediate target moving at a fixed speed.
  - A spring can also drive a character controller: the spring's "position" is the velocity, its goal is the desired velocity, and its velocity is the acceleration.
  - [Holden](https://theorangeduck.com/page/spring-roll-call)
- Ryan Juckett, "Damped Springs" (2012-07-20, updated 2020-11-29):
  - ODE: `a + 2ωζv + ω²x = 0`, with `ω = sqrt(k/m)` and `ζ = β/(2·sqrt(mk))`.
  - Critically damped: `x(t) = ((v0 + x0ω)t + x0)e^(−ωt)`, `v(t) = (v0 − (v0 + x0ω)ωt)e^(−ωt)`.
  - Under-damped, with `α = ω·sqrt(1−ζ²)`: `x(t) = e^(−ωζt)(x0·cos αt + ((v0 + ωζx0)/α)·sin αt)`.
  - The update is linear in the state: `x' = posPos·x + posVel·v`, `v' = velPos·x + velVel·v`.
  - Critical-case coefficients, with `E = e^(−ωΔt)`: posPos = E(1+ωΔt), posVel = ΔtE, velPos = −ω²ΔtE, velVel = E(1−ωΔt).
  - Coefficients can be cached for a fixed Δt and shared between springs with the same ω and ζ.
  - Near-critical ζ (within ε = 0.0001) uses the critical branch, which avoids dividing by a near-zero α. If ω < 0.0001 the update is the identity.
  - [Juckett, Damped Springs](https://www.ryanjuckett.com/damped-springs/)
- Allen Chou, "Game Math: Precise Control over Numeric Springing" (2015-04-08), implicit Euler:
  - `Δ = (1 + 2hζω) + h²ω²`
  - `x' = ((1 + 2hζω)x + h·v + h²ω²·x_t)/Δ`
  - `v' = (v + hω²(x_t − x))/Δ`
  - Parameterise by oscillation frequency, `ω = 2πf`, and by decay: the fraction `p_d` remaining after time `t_d` gives `ζ = ln(p_d)/(−ω·t_d)`.
  - Example: p_d = 0.1, t_d = 0.5 s, f = 2 Hz gives ζ ≈ 0.367. The post's own animation uses ω = 8π (4 Hz) and ζ = 0.23.
  - The article does not itself compare stability with explicit methods.
  - [Allen Chou](https://allenchou.net/2015/04/game-math-precise-control-over-numeric-springing/)

#### t3ssel8r's "second-order dynamics" (f, ζ, r)
- Video: "Giving Personality to Procedural Animations using Math" by t3ssel8r. Hackaday covered it on 2022-06-30 (Matthew Carlson) and described:
  - "a semi-implicit Euler solver-based system" for procedural (IK/FK) animation.
  - "three parameters to control the system's frequency, dampening, and initial response".
  - Positions can "explode outwards" if timesteps get too large, and eigenvalues are used to find a minimum timestep.
  - [Video](https://www.youtube.com/watch?v=KPoeNZZ6H4s); [Hackaday 2022-06-30](https://hackaday.com/2022/06/30/a-math-based-personality-for-games)
- Constants and update, as implemented in a community port that cites the video:
  - `k1 = z/(π·f)`, `k2 = 1/((2πf)²)`, `k3 = r·z/(2πf)`.
  - Velocity estimate: `xd = (x − x_prev)/T`.
  - Stability clamp: `k2_stable = max(k2, T²/2 + T·k1/2, T·k1)`, with the comment "Clamp k2 to guarantee stability without jitter".
  - Then `y += T·yd`, followed by `yd += T·(x + k3·xd − y − k1·yd)/k2_stable`.
  - [metaphore gist](https://gist.github.com/metaphore/51aa5bfb699365f7701cfb38f402cd3d); same structure in [Andicraft's Godot gist](https://gist.github.com/Andicraft/ab605dda924a0321e755abf8f573ebd7), which can also take a supplied input velocity (`setVelocity`) in place of the finite difference.
- Parameter meanings, from the port's comments:
  - f in Hz ("things will move faster if this is high").
  - z: at 0 "it will never stop vibrating"; between 0 and 1, "a cool settling spring motion"; 1 is critical; above 1 slow.
  - r: below 1 responds slowly; exactly 1 follows immediately; above 1 overshoots.
  - Another port's docs add that negative R makes the system move backwards at first (anticipation).
  - [Andicraft gist](https://gist.github.com/Andicraft/ab605dda924a0321e755abf8f573ebd7); [chemicalcrux docs](https://chemicalcrux.github.io/vrc-docs/docs/code/best.crux.animator-dynamics/sources/second-order-dynamics)

#### A shipped example: Overgrowth's fixed-step smoothing (open-source AngelScript)
- Overgrowth advances time in fixed sub-frames (`Timestep ts(time_step, num_frames)`).
  - It smooths with per-frame retention factors raised to the frame count, e.g. `tilt = tilt·pow(_tilt_inertia, ts.frames()) + target_tilt·(1 − pow(_tilt_inertia, ts.frames()))`.
  - It also has a `Spring` class: `velocity += (target_value − value)·ts.step()·stiffness; velocity *= pow(damping, ts.frames())`.
  - Camera shake decays by looping `camera_shake *= 0.95` once per fixed sub-frame, which is equivalent to `pow(0.95, frames)`.
  - [Overgrowth aschar.as](https://raw.githubusercontent.com/WolfireGames/overgrowth/main/Data/Scripts/aschar.as)

### Inferences
- **t3ssel8r ↔ standard form (my derivation).**
  - `y + k1·y' + k2·y'' = x + k3·x'` gives `ω² = 1/k2`, so ω = 2πf, and `2ζ/ω = k1`.
  - Then `k3 = r·k1/2`.
  - `r = 2` makes `k3 = k1`: the input drives the output through both a spring and a damper, like a mass tied to a moving point by a spring and a dashpot.
  - `r = 0` is a pure spring connection: zero initial velocity response.
- **Stability limit of that semi-implicit update (my derivation, for the gist's update order).**
  - Linearised, the step matrix is `[[1, T], [−T/k2, 1 − T²/k2 − T·k1/k2]]`.
  - It is stable iff `k2 > T²/4 + T·k1/2`, i.e. `T < sqrt(k1² + 4k2) − k1 = (2/ω)(sqrt(1+ζ²) − ζ)`.
  - Equivalently, the highest stable frequency is `f_max = (sqrt(1+ζ²) − ζ)/(π·T)`.
  - At ζ = 1: about 7.9 Hz at 60 fps, 4.0 Hz at 30 fps, 2.6 Hz at 20 fps, and 1.3 Hz during a single 100 ms hitch.
  - At ζ = 0.5: 11.8 Hz, 5.9 Hz, 3.9 Hz and 2.0 Hz respectively.
  - So a 5 Hz, ζ = 0.5 "head" spring goes unstable below about 25 fps (T_crit ≈ 39 ms) without the clamp.
  - With the clamp at 20 fps, k2 rises from 0.00101 to 0.00205, so the spring behaves like ≈3.5 Hz: stable, but softer than at 60 fps.
  - t3ssel8r's clamp (T²/2, not T²/4) is stricter than the bare stability bound, consistent with its "without jitter" comment.
- **Choose by channel.**
  - Exact critically damped spring (Holden/Juckett) for torso lean, head stabilisation, root follow and any channel that must not explode on a hitch.
  - Exact under-damped spring (Juckett coefficients, recomputed per frame for variable dt: one exp plus one sin/cos per shared (ω, ζ, dt)) for deliberate wobble.
  - t3ssel8r's f/ζ/r only where its anticipation or overshoot (r ≠ 1 shaping) is wanted. Then clamp k2 and sub-step: `n = ceil(dt / (0.5·T_crit))`.
  - Implicit Euler (Chou) is unconditionally stable for a damped linear oscillator (A-stable; standard numerical-analysis result, not stated in the article). It adds numerical damping that grows with h, so it is stable but not frame-rate independent.
- **The exact forms are frame-rate independent only when the goal is held constant across the step.** For a goal that moves continuously (the mount's lean target), pass the goal velocity (Holden's `q`, or t3ssel8r's supplied `xd`) or accept a small dt dependence. Don't finite-difference noisy, network-interpolated inputs at 20 fps; use the known velocity.
- **"Halflife" is approximate for the critical spring (my check).**
  - With `y = 2·ln2/h`, a spring released from rest is still at `(1 + 2ln2)·e^(−2ln2) ≈ 0.60` of its offset after time h, not 0.5.
  - Conversions: `ω = 2·ln2/h`. So h = 0.05 s ≈ 4.4 Hz, h = 0.1 s ≈ 2.2 Hz, h = 0.2 s ≈ 1.1 Hz, and h = 0.3 s ≈ 0.74 Hz.
- **Converting Overgrowth's per-frame constants**, assuming its 120 Hz step, which its `Δv·120/frames` acceleration code implies (§2): per-frame retention k gives time constant `τ = −(1/120)/ln k`.
  - k = 0.95 → τ ≈ 0.16 s (half-life 0.11 s); 0.9 → 0.079 s; 0.8 → 0.037 s.
  - Any scripted rider can reuse this `pow(k, dt·120)` idiom as a frame-rate-independent first-order smoother.
- **Starting values for a rider.** These are my suggestions, to be tuned and grounded against §2's measured human data:
  - Pelvis/torso lean: critically damped at 0.7–1.5 Hz (h ≈ 0.15–0.3 s).
  - Chest relative to pelvis: an extra lag of ~0.05–0.1 s.
  - Head stabilisation: critically damped at 2–4 Hz, toward a world-space target.
  - Arms and hands: ζ ≈ 0.6–0.8 at 2–3 Hz for a little overshoot.
  - Optional t3ssel8r r ≈ 1.5–2 on the arms for overshoot, or r < 0 for wind-up on deliberate actions.

### Gaps
- t3ssel8r's own written derivation and his pole-zero-matching branch, used for large timesteps or very fast systems, could not be read: the Patreon page returned 403. The exact pole-matching formulas are not verified here. A search summary said pole matching is used for large or stiff steps, and that a viewer noted implicit Euler is unconditionally stable for this equation. The upload date is also unverified: Hackaday covered the video on 2022-06-30, and one search summary said it was published 2022-06-29.
- No source gave measured "good" frequencies for game torsos or heads. The suggestions above are inferred from human biomechanics (§2) and Overgrowth's constants.

## 2. Modelling a seated rider's balance on a moving base: lean, lag, centripetal effects and head stabilisation

### Takeaway
Model the rider's upper body as an inverted pendulum on the saddle, held up by a heavily damped spring (the muscles) and driven by the mount's acceleration in the mount's local frame. Measured humans have a first fore-aft and lateral mode near 0.7 Hz, heavily damped, when unsupported.

There are two strategies, and the rider should blend between them:
- **Passive (passenger):** pushed opposite to the acceleration, so it lags back on a surge, pitches forward on a stop and swings outward in a turn.
- **Active (driver or skilled rider):** leans into the apparent gravity, like a motorcyclist at `θ = arctan(v²/(g·r))`.

Real riders' trunks follow the pelvis with a slight delay. Their heads move out of phase, which is how they stabilise gaze.

### Cited Findings

#### Mechanics
- Inverted pendulum on a cart (θ = 0 upright): `ℓ·θ̈ − g·sinθ = ẍ·cosθ`. The base acceleration ẍ tips the pendulum. With vertical pivot motion y(t) (Kapitza): `ℓ·θ̈ − ÿ·sinθ = g·sinθ`, so vertical acceleration of the base acts like a change in gravity — [Wikipedia, Inverted pendulum](https://en.wikipedia.org/wiki/Inverted_pendulum)
- Steady-turn lean: `θ = arctan(v²/(g·r))`; e.g. 10 m/s on a 10 m radius gives 45.6°. A rider "can lean with respect to the bike in order to keep either the torso or the bike more or less upright." Turns begin with a brief countersteer — [Wikipedia, Bicycle and motorcycle dynamics](https://en.wikipedia.org/wiki/Bicycle_and_motorcycle_dynamics)

#### Measured human magnitudes and timings
- Seated apparent mass (Fairley & Griffin 1990, J. Sound Vib. 139(2):299–306; 8 subjects, random vibration 0.25–20 Hz):
  - Without a backrest the body shows two heavily damped modes: the first at ≈0.7 Hz in both fore-aft and lateral directions, the second at ≈1.5–3 Hz (weaker laterally).
  - With a backrest there is one mode, ≈3.5 Hz fore-aft and ≈1.5 Hz lateral.
  - [TRID record](https://trid.trb.org/View/353310)
- Car passengers in evasive manoeuvres (Chalmers; 9 belted male front-seat passengers at 73 km/h; IRCOBI 2018 paper plus thesis):
  - Peak lateral acceleration was 5.8 m/s² in lane changes. Lane change with braking reached 5 m/s² lateral and −5.6 m/s² longitudinal, over ≈2 s.
  - Head and T1 moved mainly sideways toward the left in right turns and toward the right in left turns, i.e. outward.
  - The main head rotation was lateral flexion, averaging about 10° (toward the left; the manoeuvre began with a right turn).
  - The head moved slightly further than T1. Braking added forward head and torso displacement.
  - Pre-tensioned belts lowered displacements. Muscles opposing the torso movement activated, and some activated ≈120 ms after belt pre-tension began.
  - [Chalmers thesis full text](https://web-test.research.chalmers.se/publication/505297/file/505297_Fulltext.pdf); [record](https://research.chalmers.se/publication/505297)
- Drivers vs passengers (Wada et al.): drivers tilt their heads toward the centre of a curve (centripetally), while passengers' heads move the other way. In a 2012 real-car study, active head tilt against the centrifugal acceleration reduced carsickness — [Wada et al., arXiv 1504.08255](https://arxiv.org/pdf/1504.08255); [model paper, arXiv 1711.00747](https://arxiv.org/pdf/1711.00747); [Ritsumeikan summary](https://www.ritsumei.ac.jp/research/radiant/eng/robot_ai/story9.html)
- Horse riders, sitting trot (Engell, Clayton, Egenvall, Weishaupt, Roepstorff 2016, Comp. Exerc. Physiol. 12(1):27–33):
  - In a passive posture, the pelvis, trunk and head each show **two pitching cycles per stride**.
  - "Compared with pelvic movements, trunk movements were slightly delayed and head movements were out-of-phase."
  - Active riding pitched the pelvis and trunk further back.
  - [sonar.ch record](https://sonar.ch/global/documents/203996)
- Rider trunk range of motion: 5.9°, 4.1° and 4.7° at walk, (rising) trot and canter. This was a preliminary video study of 5 riders — [Cambridge, Comparative Exercise Physiology](https://www.cambridge.org/core/journals/equine-and-comparative-exercise-physiology/article/preliminary-investigation-of-rider-position-during-walk-trot-and-canter/ED52DCF228099F262D59720893FC444F)
- Riding-simulator coordination (Wilkins et al. 2022): the trunk and pelvis stayed tightly coupled to the simulator's vertical motion, while the head and feet varied more. Larger perturbations, as in extended trot, reduced the "independent seat" — [Hartpury record](https://pure.hartpury.ac.uk/en/publications/coordination-variability-reveals-the-features-of-the-independent-/). A 2024 IMU study reports that riders attenuate the horse's accelerations between pelvis and trunk, scaled to horse acceleration — [ISBS 2024](https://commons.nmu.edu/isbs/vol42/iss1/237/)
- Head stabilisation in locomotion (Pozzo, Berthoz & Lefort 1990, as summarised secondarily): head pitch in the sagittal plane is held within a few degrees. Head pitch and vertical translation work together so the gaze axis passes near a fixed point, and are roughly 180° out of phase in running and hopping. The head acts as an "inertial guidance platform" — [NASA NTRS document](https://ntrs.nasa.gov/api/citations/20080026154/downloads/20080026154.pdf)

#### How a shipped game maps motion to lean (Overgrowth, open-source script)
- Acceleration tilt from a finite difference of velocity, smoothed:
  - `accel_tilt = mix((velocity − old_vel)·120/ts.frames(), accel_tilt, pow(0.95, ts.frames()))`, decaying with `accel_tilt *= pow(0.8, frames)` when not moving.
  - Speed tilt: `target_tilt = velocity·0.5/charScale`, then `target_tilt += accel_tilt/charScale` with the vertical component zeroed.
  - Tilt follows target_tilt with per-frame inertia 0.9 on the ground and 0.95 in the air.
  - Tilt is applied after animation as a whole-body rotation about `cross(up, tilt)` by `length(tilt)` degrees.
  - Airborne: `target_tilt = horizontalVelocity·2` plus a flail of `sin(time·5)·10` and `cos(time·3 + 0.75)·10`.
  - [Overgrowth aschar.as](https://raw.githubusercontent.com/WolfireGames/overgrowth/main/Data/Scripts/aschar.as)
- Overgrowth's script also holds torso and head springs, in AngelScript functions that return early. The live versions are C++ (`CDoHeadIK`, `CDoChestIK`), so these may not be the values that ship:
  - `torso_damping = 0.93`, `torso_stiffness = 0.5`, `head_damping = 0.9`, `head_stiffness = 0.8`.
  - Idle overrides: `torso_stiffness → mix(…, 0.03, idle_look_amount)`, `head_stiffness → mix(…, 1.0, idle_look_amount)`.
  - Chest update: `chest_angle_vel += (target_chest_angle − chest_angle)·torso_stiffness·num_frames`.
  - Head update: `head_angle_vel *= pow(head_damping, num_frames); head_angle += head_angle_vel·time_step·num_frames`.
  - Idle centre-of-mass sway: `com_offset_vel += (target_com_offset − com_offset)·5·time_step·num_frames`.
  - [Overgrowth aschar.as](https://raw.githubusercontent.com/WolfireGames/overgrowth/main/Data/Scripts/aschar.as)

### Inferences
- **Overgrowth's springs in physical units** (my conversion, assuming the 120 Hz fixed step that its `Δv·120/frames` acceleration code implies). A per-frame stiffness κ added to velocity each frame means `ω² = 120·κ`, and a per-frame velocity retention k means a decay rate `c = −120·ln k`, so `ζ = c/(2ω)`.
  - Torso (κ 0.5, k 0.93): ≈1.2 Hz, ζ ≈ 0.56.
  - Head (κ 0.8, k 0.9, assuming its stiffness line mirrors the chest's): ≈1.6 Hz, ζ ≈ 0.65.
  - Block-flinch `Spring` (stiffness 300/150 per s², damping 0.8/0.86 per frame, assuming `value += velocity·step`): ≈2.8 Hz, ζ ≈ 0.77, and ≈1.9 Hz, ζ ≈ 0.74.
  - Acceleration tilt smoothing (0.95 per frame): τ ≈ 0.16 s.
  - These sit close to the human seated modes (0.7–3 Hz, heavily damped) and are a reasonable anchor for a rider.
- **Mount acceleration in the rider frame.**
  - `a_world = (v_t − v_{t−1})/dt` from the mount's own (locally simulated or smoothed) velocity, then `a_local = R_mountᵀ·a_world`, low-passed with τ ≈ 0.1–0.2 s (Overgrowth's 0.95 per 1/120 s ≈ 0.16 s).
  - Centripetal (lateral) acceleration is better taken as `a_lat = speed × yawRate`, or `v²/r`, than double-differenced from positions. It is much less noisy under network jitter.
- **Torso as a damped inverted pendulum (linearised from the cart equation, plus a muscle spring).**
  - `θ̈ = ω²·(θ_goal − θ) − 2ζω·θ̇ − G·a_local`, per pitch and roll axis.
  - Steady deflection is then `θ_goal − G·a/ω²`, so lag and lean emerge in proportion to acceleration.
  - Starting point from human data: ω/2π ≈ 0.7–1.5 Hz and ζ ≈ 0.7–1.0, matching "heavily damped".
- **Passive vs active blend.**
  - Passive passenger (stunned, NPC): `θ_goal = 0` (upright in the saddle frame); the forcing alone throws the torso back on a surge, forward on braking and outward in turns.
  - Active rider (the player's own rider): `θ_goal = −arctan(a_lat/g_eff)` for roll and a forward lean into acceleration for pitch, so the torso aligns with apparent gravity like the motorcycle formula. Mix the two with an "alertness" weight.
  - This mirrors the measured driver-vs-passenger difference (Wada) and the slight trunk delay behind the pelvis (Engell).
- **A banking mount.** If the shark rolls into turns, part of the lean is already supplied. The rider leans only the remainder, `arctan(a_lat/g_eff) − bank`.
  - Underwater there is no strong gravity cue, so `g_eff` is a feel parameter. A lower g_eff gives bigger leans.
- **Magnitudes to aim for.**
  - Belted car passengers show about 10° of head flexion at ~0.6 g lateral, roughly 1.7° per m/s² for the head with muscles engaged. An unbelted rider should exceed that.
  - Normal riding keeps the trunk within ~4–6° of pitch, so idle bobbing should be small.
  - Overgrowth uses about 1° of whole-body tilt per unit/s² of acceleration and 0.5° per unit/s of speed, scaled by character size.
- **Head stabilisation.**
  - Solve the head last, toward a world-space orientation: horizon-level, or toward the look target.
  - Cancel a weight w ≈ 0.6–0.9 of the trunk's pitch and roll (out-of-phase head, Engell; a few degrees of residual pitch, Pozzo), within neck limits.
  - Smooth it with a critically damped spring at ~2–4 Hz.
  - Vertical jolts (Kapitza term) should mainly compress the spine and bob the head. Let the head lag vertically while staying rotation-stabilised.
- **Reaction latency.** Add ~100–150 ms before the "active" correction ramps in after a sudden change; ≈120 ms reflex onset was observed. Before then, the passive response dominates.

### Gaps
- Head-neck natural frequency and damping for seated people, and Chalmers' head-displacement values in mm, which are in the IRCOBI paper's corridors and were not extracted, were not found in readable form.
- Sitting-trot range-of-motion values in degrees from Engell 2016: only the abstract was read.
- No game postmortem on mounted riders (Red Dead Redemption 2 horses, Shadow of the Colossus climbing, Assassin's Creed horses) was found with technical detail.
- The Pozzo 1990 primary paper was not read. Its figures come via secondary summaries.

## 3. Impacts and sudden stops: detection, impulse injection, saturation, additive hit reactions, hit-stop and recovery

### Takeaway
Shipped games handle hits by injecting a capped impulse into a spring or tilt state, then letting it decay. Overgrowth sets a hit tilt of 20° × force and feeds collision impacts into a flinch spring through a dead-zone + linear + cap mapping. It combines repeated hits with `max()`, not a sum. Sudden stops come from the same acceleration-to-lean path as everything else, with explicit events for collisions. Hit-stop runs about 9–14 frames at 60 Hz in fighting games, but freezing the shared world is a problem in multiplayer.

### Cited Findings
- Overgrowth hit and impact handling:
  - A hit sets tilt directly: `tilt = GetAdjustedAttackDir(dir)·20.0·force_mult`. The normal tilt smoothing then carries it back to target.
  - Block-flinch spring injection uses a dead zone, linear gain and a cap, combined with max:
    - Ground collisions: `value = max(value, min(0.7, impact·0.8 − 1.0))`.
    - Air collisions: `max(value, min(1.0, impact·2.0 − 1.0))`.
    - The spring runs at stiffness 300 and damping 0.8 within 0.3 s of an active block, otherwise 150 and 0.86.
  - Hit-reaction state: velocity decays `*= pow(0.95, frames)`. The reaction ends after 0.6 s, or 0.2 s when blocking.
  - Impact damage only above `impulse_hardness > 5`, with `damage = impulse·0.005·fall_damage_mult`.
  - [Overgrowth aschar.as](https://raw.githubusercontent.com/WolfireGames/overgrowth/main/Data/Scripts/aschar.as)
- Squirrel Eiserloh, GDC 2016 "Math for Game Programmers: Juicing Your Cameras With Math", the "trauma" model:
  - Hits add to a trauma value, which decays over time.
  - Shake magnitude is trauma raised to a power (trauma² or ³), so small hits barely register while big ones dominate.
  - The exponent comes from secondary implementations, not the slides.
  - [GDC Vault](https://gdcvault.com/play/1023146/Math-for-Game-Programmers-Juicing); [Bevy example](https://bevy.org/examples/camera/2d-screen-shake/)
- Hit-stop (hitlag):
  - Both objects freeze briefly to add impact.
  - Community frame counts (60 Hz): light ≈9, medium ≈11, hard ≈13 frames; old Street Fighter II ≈14 for all strengths — [critpoints.net](https://critpoints.net/2017/05/17/hitstophitfreezehitlaghitpausehitshit/)
  - Sakurai: prominent in 2D fighters and much less noticeable in Tekken and Virtua Fighter, and hard hits sometimes add screen shake — [My Nintendo News](https://mynintendonews.com/2015/11/12/sakurai-talks-about-the-term-hitstop-used-in-fighting-games/)
  - Freezes open a window for a third fighter to step in, which is a problem beyond one-on-one — [Source Gaming translation](https://sourcegaming.info/2015/11/11/thoughts-on-hitstop-sakurais-famitsu-column-vol-490-1/)
- Offset-and-decay as a general "additive reaction" mechanism. Holden's spring inertialization:
  - Records `off_x = (src_x + off_x) − dst_x` and `off_v = (src_v + off_v) − dst_v`.
  - Each frame decays them with `decay_spring_damper_exact` and outputs `in + off`. This can overshoot, which a polynomial blend does not.
  - [Holden](https://theorangeduck.com/page/spring-roll-call)
- Bollo's quintic inertialization matches the pose difference and velocity at the start and controls the initial acceleration, which "enforce[s] an overshoot-free transition" — [Bollo, SIGGRAPH 2017 Talks](https://history.siggraph.org/wp-content/uploads/2022/09/2017-Talks-Bollo_High-Performance-Animation-in-Gears-of-War-4.pdf)
- Physical reaction timing: belted passengers' braking added forward head and torso displacement, with muscle activation ≈120 ms after the belt's pre-tension began — [Chalmers thesis](https://web-test.research.chalmers.se/publication/505297/file/505297_Fulltext.pdf)

### Inferences
- **Event-driven first, signal-driven second.**
  - Fire explicit impulses from game events: bite landed, bitten, rammed, hit the seabed or a wall, boost start or stop. For the local shark these are known exactly.
  - Use filtered longitudinal acceleration for continuous surges and stops.
  - Use jerk (`Δa/dt` on the filtered signal) only as a trigger for a "lurch" accent. Finite-difference jerk at 20 fps with jittery interpolation is mostly noise.
- **Impulse injection into the exact springs.** Add to the spring's velocity state: `θ̇ += Δθ̇`, plus optionally a small direct position kick for the first frame.
  - Soft saturation: `Δθ̇ = θ̇_max·tanh(J/J_ref)`. This is linear for small hits and asymptotic for huge ones; Overgrowth's `min(cap, gain·J − deadzone)` is the hard-clamped equivalent.
  - Combine repeated hits with `max(current, new)`, as Overgrowth does, or a trauma accumulator clamped to 1, so stacked hits can't build up infinite energy.
- **Direction.** Use the impulse direction in the rider's local frame. A frontal hit or sudden stop pitches the torso forward and the head forward then back (whiplash-like: the head lags the chest). A side hit rolls the torso away from the hit and the head further. Arms flare via their under-damped springs (ζ ≈ 0.5).
- **Throw-off threshold, with hysteresis.** Switch to the thrown state (§6) when any of these holds:
  - the impulse J exceeds J_throw;
  - the torso spring's deflection exceeds a limit (e.g. 50–60°);
  - |a_local| stays above an "ejection g" for more than ~0.15 s.
  - Below the threshold, the hands' grip IK holds and only the spring layer reacts.
- **Recovery timing.**
  - Passive peak within ~0.1–0.25 s.
  - Active correction from ~0.12 s.
  - Settle in 0.5–1.0 s; Overgrowth's hit reactions end at 0.6 s.
  - Critically damped springs at h ≈ 0.15–0.3 s give that settle time by construction.
- **Hit-stop in a multiplayer shark game.** Don't freeze simulation time (Sakurai's third-fighter problem). Freeze only the local presentation: hold the rider's and target's procedural pose layers for ~50–100 ms while the simulation continues, then release, letting inertialization absorb the jump.

### Gaps
- No primary source was found for a shipped game using `tanh` saturation or jerk thresholds for character hit reactions. These are suggested here, not documented practice.
- Eiserloh's exact formulas: the slides were not read.

## 4. Inverse kinematics for limbs: two-bone IK with a pole, FABRIK, CCD, look-at chains, grips and saddles, joint limits, retargeting

### Takeaway
For a rider, nearly everything is **analytic two-bone IK**: hands to grip points on the mount, and feet and knees against the flank. Use a pole or "knee direction" vector, plus a reach clamp with an epsilon to avoid pops and flips. FABRIK is the cheap iterative choice for longer chains such as a spine (≈10× faster than CCD in its paper). CCD is cheap per iteration but curls unnaturally. Look-at weights spread over spine, head and eyes with clamping are standard engine practice.

### Cited Findings
- Holden "Simple Two Joint IK" (18/01/2017):
  - Clamp the reach: `lat = clamp(length(t − a), eps, lab + lcb − eps)`, eps = 0.01.
  - Current angles: `acos(clamp(dot(normalize(c−a), normalize(b−a)), −1, 1))`.
  - Desired angles by the law of cosines:
    - `ac_ab_1 = acos(clamp((lcb² − lab² − lat²)/(−2·lab·lat), −1, 1))`
    - `ba_bc_1 = acos(clamp((lat² − lab² − lcb²)/(−2·lab·lcb), −1, 1))`
  - Bend axis `axis0 = normalize(cross(c−a, b−a))`. Rotate the hip by `ac_ab_1 − ac_ab_0` and the knee by `ba_bc_1 − ba_bc_0`, with axes converted into each joint's local space.
  - Then swing the heel onto the target about `axis1 = normalize(cross(c−a, t−a))`.
  - The plane-normal axis is unstable when the leg is nearly straight, causing "popping". The fix is `axis0 = normalize(cross(c−a, d))`, with d the direction the knee points (e.g. `quat_rotate(b_gr, (0,0,1))`).
  - [Holden, Simple Two Joint IK](https://theorangeduck.com/page/simple-two-joint)
- FABRIK (Aristidou & Lasenby, Graphical Models 73 (2011) 243–260):
  - Joints are treated as points, with segment lengths `d_i`.
  - Unreachable targets: straighten the chain toward the target with `λ_i = d_i/|t − p_i|`, `p_{i+1} = (1−λ_i)·p_i + λ_i·t`.
  - Forward pass: set `p_n = t`, then for i = n−1…1, `p_i = (1−λ_i)·p_{i+1} + λ_i·p_i` with `λ_i = d_i/|p_{i+1} − p_i|`.
  - Backward pass: reset `p_1 = b` (the root), then `p_{i+1} = (1−λ_i)·p_i + λ_i·p_{i+1}`.
  - Repeat while `|p_n − t| > tol`.
  - [FABRIK paper (PDF copy)](https://perso.liris.cnrs.fr/alexandre.meyer/teaching/master_charanim/M2_3_video_IK_Procedurale/FABRIK.pdf)
- FABRIK benchmarks, from the same paper (unoptimised MATLAB on a Pentium Dual 2.2 GHz; 900 mm chain, 600 mm target distance, tolerance 1e-3 mm):
  - FABRIK averaged 15.4 iterations and 13.2 ms to reach a reachable target, and "67 iterations and 62 ms for an unreachable target".
  - The same paragraph also says that for this unconstrained model, FABRIK converges on an unreachable target "in just 1 iteration and only 0.2 ms". The two statements conflict as extracted, or refer to different set-ups.
  - CCD averaged 26 iterations and 123 ms to reach a reachable target, and almost 400 iterations (4 s) for an unreachable one.
  - FABRIK was "approximately 10 times faster than the CCD method and a thousand times faster than the Jacobian-based methods".
  - CCD "can roll and unroll itself before reaching the target" and "overemphasise[s] the movements of the joints closer to the end effector".
  - Constrained FABRIK gave "visually realistic postures without oscillations and discontinuities".
  - [FABRIK paper](https://perso.liris.cnrs.fr/alexandre.meyer/teaching/master_charanim/M2_3_video_IK_Procedurale/FABRIK.pdf)
- Joint limits are slightly harder to add to FABRIK than to CCD, because FABRIK moves joints as points rather than rotating them. It is preferred for spines and long chains — [Vulkan tutorial, FABRIK (secondary)](https://docs.vulkan.org/tutorial/latest/Advanced_glTF/Procedural_Animation_IK/03_fabrik.html)
- Look-at weight distribution: Unity's `Animator.SetLookAtWeight(weight, bodyWeight = 0, headWeight = 1, eyesWeight = 0, clampWeight = 0.5)` — [Unity docs](https://docs.unity3d.com/400/Documentation/ScriptReference/Animator.SetLookAtWeight.html)
  - bodyWeight is "the influence weight (0–1) of the look-at goal on the spine bones".
  - clampWeight 0 "disables clamping" and 1 "enforces strict rotation limits".
  - [TLookAtIK bodyWeight](https://docs.unity.cn/cn/tuanjiemanual/1.8/ScriptReference/Animations.TLookAtIK-bodyWeight.html); [clampWeight](https://docs.unity.cn/cn/tuanjiemanual/1.8/ScriptReference/Animations.TLookAtIK-clampWeight.html)
- Solver order matters: with Final IK, a full-body IK pass that runs after LookAtIK changes the spine and undoes the look direction, so the execution order has to be set explicitly — [Unity forum, Final IK](https://discussions.unity.com/t/final-ik-full-body-ik-aim-look-at-fabrik-ccd-ik-1-0-released/525769?page=273)
- Retargeting procedural poses: Ubisoft's "IK Rig: Procedural Pose Animation" (Alexander Bereznyak, GDC 2016) — [GDC Vault](https://gdcvault.com/play/1022984/IK-Rig-Procedural-Pose); [80.lv](https://80.lv/articles/how-ubisoft-revolutionises-animation-in-games)
  - It shares animations across very different characters ("turn humans into octopuses"), and reacts at runtime to obstacles, props and character stats such as fatigue or injury.
  - Rules are evaluated every frame to produce IK targets, which the IK solver turns into bone rotations.
  - A shared "IK Rig definition" lets any rig that maps to it reuse other rigs' animations.
  - One summary notes the talk's examples were pre-rendered, not real-time.
- Overgrowth's secondary arms: `arm_drag = 0.92`, `arm_stiffness = mix(0.9, 0.97, arm_loose)`, ear damping 0.95 per frame — [Overgrowth aschar.as](https://raw.githubusercontent.com/WolfireGames/overgrowth/main/Data/Scripts/aschar.as)

### Inferences
- **Grips on a moving mount.**
  - Define grip sockets (e.g. the dorsal fin's leading edge, left and right) and leg sockets (knee and heel points on the flanks) in the mount's local frame, at a fixed body station.
  - Read them **after** the mount's own procedural swim pose for that frame. Then run the rider's IK, so hands stay locked to the moving fin with no sliding.
  - Never IK to positions sampled before the mount's update; that gives a one-frame lag, which looks like sliding at 20 fps.
- **Girth.** For legs around a body of varying girth, compute the flank surface point under the rider's thigh from the mount's cross-section half-width at the saddle station, scaled by the mount's growth.
  - Place the knee target slightly outward of it, with the pole vector = the mount's lateral axis, so knees always point out and can't flip inward.
  - Clamp the heel target to the reachable range with eps (Holden).
- **Overreach as a gameplay cue.** If a grip target exceeds reach by more than ~10%, for example on a very large mount or during violent rolling, release that hand: blend its IK weight to 0 over ~0.1 s and let the arm spring flail. This reads as "losing grip" and is cheaper than a stretched pose.
- **Spine and neck look and lean.** Distribute a desired chest or head rotation over k bones with fixed weights, e.g. lower spine 0.15, upper spine 0.25, neck 0.3, head 0.3. Clamp each bone's share to its limit and push any excess up the chain.
  - Rotation splitting is cheaper and more stable than running FABRIK on a 3–5 bone spine every frame. Keep FABRIK for long, unpredictable chains such as tails or tentacles.
- **Retargeting between avatar types** (different limb lengths and scales):
  - Express procedural targets in mount space and limb-length units.
  - Scale angular gains by nothing and linear offsets by character scale; Overgrowth divides tilt by `GetCharScale()`.
  - Let two-bone IK absorb proportion differences.

### Gaps
- No primary source on foot or hand planting on a *moving* surface (vehicles, mounts) was found beyond the general IK Rig description.
- Joint-limit handling for twist and swing (e.g. swing-twist decomposition) was not researched.

## 5. Layered procedural animation: base pose, additive layers, IK, post-process, masks and combining with the mount's motion

### Takeaway
The standard stack is base pose, then masked additive layers, then IK, then post-process. Transitions are increasingly handled as post-process inertialization: Gears of War 4 found it 60% cheaper than crossfades, and it is built into Unreal. For a rider, the mount's final swim pose defines the saddle frame. The rider's spring layers are additive on top of a seated base. IK and head stabilisation run last.

### Cited Findings
- Unreal blend nodes — [Unreal docs, blend nodes](https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-blueprint-blend-nodes-in-unreal-engine)
  - **Apply Additive / Apply Mesh Space Additive** adds an additive pose to a base pose, scaled by alpha.
  - **Layered Blend per Bone** works by Branch Filter (bone name plus a **Blend Depth** that tapers the weight down the chain; 0 means full weight on the bone and all its children, negative means favour the base) or by Blend Mask. It has options to blend rotation and scale in mesh space or local space.
  - **Inertialization** is "a post-process alternative to traditional crossfading". It records the offset between the incoming and outgoing animations, fades it out, and stops evaluating the source pose. Short blends work best, and frequent interruptions can degrade quality.
  - The engine's **Dead Blending** node is marked experimental.
- Bollo (Gears of War 4, SIGGRAPH 2017 Talks) — [Bollo 2017](https://history.siggraph.org/wp-content/uploads/2022/09/2017-Talks-Bollo_High-Performance-Animation-in-Gears-of-War-4.pdf); also [GDC 2018 "Inertialization"](https://www.gdcvault.com/play/1025331/Inertialization)
  - Blended transitions "effectively doubl[e] the computational cost" while they run.
  - Inertialization cuts to the target and adds a quintic curve that starts at the source−target pose difference and velocity and reaches zero by the end.
  - It is 60% cheaper overall: 12 µs vs 30 µs on Xbox One.
- Holden's spring inertialization (offsets decayed by `decay_spring_damper_exact` and added to the input; the author says it is the method used in Learned Motion Matching) — [Holden, Spring-It-On](https://theorangeduck.com/page/spring-roll-call)
- Holden's dead blending (25/02/2023) — [Holden, Dead Blending](https://theorangeduck.com/page/dead-blending)
  - At a transition, store the source's position and velocity. Extrapolate them with a damper-decayed velocity, `v *= fast_negexp(0.69314718056·dt/halflife)`.
  - Blend the extrapolation into the live input with `alpha = smoothstep(t/blendtime)`; 0.2 s is "a normal blend time".
  - Rotations are extrapolated with `quat_from_scaled_angle_axis(dt·ω)`.
  - It needs only the current pose, while offset inertialization needs source and destination poses and velocities.
- Overgrowth applies its procedural whole-body tilt late, in `FinalAnimationMatrixUpdate`: `tilt_axis = normalize(cross(up, tilt_modifier))`, angle = `length(tilt_modifier)/180·π`. It blends out of ragdoll per bone with `mix(ragdoll_rel_mats[i], rel_mats[i], (time − unragdoll_time)·ragdoll_fade_speed)` — [Overgrowth aschar.as](https://raw.githubusercontent.com/WolfireGames/overgrowth/main/Data/Scripts/aschar.as)
- David Rosen's GDC 2014 Animation Bootcamp talk "An Indie Approach to Procedural Animation" (Wolfire; about 30 minutes) shows "simple procedural techniques to achieve interactive and fluid animations using very few key frames", from Overgrowth, Receiver and Black Shades. Rosen: "We really need animation and code to work more closely together" — [Game Developer, 2014-05-05](https://www.gamedeveloper.com/design/video-an-indie-approach-to-procedural-animation); [GDC Vault](https://gdcvault.com/play/1020049/Animation-Bootcamp-An-Indie-Approach)

### Inferences
- **A rider stack, evaluated after the mount each frame.**
  1. Saddle frame = the mount's spine-bone transform at the saddle station, after its swim pose. Low-pass its rotation for the rider's pelvis with a critically damped spring (h ≈ 0.05–0.1 s), so the tail-beat wave doesn't shake the rider rigidly. Keep translation tight, which avoids visible slip.
  2. Base pose: a static or lightly keyframed seated pose, sized to the mount by the leg IK below.
  3. Additive "response" layer: torso pitch, roll and yaw springs from §2, plus impulses from §3, applied as local rotation offsets. They are split over pelvis→spine→chest with taper weights, like a Blend Depth taper: pelvis 0.3, spine 0.3, chest 0.4.
  4. Head stabilisation in world space (§2).
  5. IK: hands to grip sockets, legs to flank sockets (§4).
  6. Post-process: inertialization offsets for state switches (mounted ↔ thrown ↔ ragdoll ↔ remount) and the presentation-only hit-stop.
- **Combining with the mount's motion.** Drive the rider from the mount's *physical* motion (acceleration, yaw rate, impulses), not from its cosmetic swim wave. Otherwise the rider "reacts" to every tail beat. If a little coupling is wanted, add the mount's body wave at the saddle as a small additive pitch, about 10–20% of the saddle bone's local oscillation.
- **Masking per body part.** Keep separate weights per region (hips, spine, head, each arm, each leg), so that, for example, a "one hand waving or pointing" overlay can mask out one arm's grip IK while the rest stays planted.

### Gaps
- Bollo's exact quintic coefficients, for the initial acceleration and the clamp on transition time, are in the members-only GDC 2018 talk and were not verified. The 2017 paper only describes the method.
- The content of Rosen's GDC 2014 talk beyond its abstract (keyframe counts, interpolation curves) was not verifiable; no transcript or slides were available. Overgrowth's script shows its procedural head and chest IK in AngelScript inside functions that return early (`if(true)`). The live versions are in C++ (`CDoHeadIK`, `CDoChestIK`), so the script's head and torso spring constants may not be the ones the game uses.

## 6. Physical animation and active ragdolls: Euphoria, Unreal Physical Animation, Overgrowth, when to switch to ragdoll and how to blend back

### Takeaway
Active ragdolls drive simulated bodies toward an animated pose with joint motors: Euphoria (GTA IV onward), Unreal's Physical Animation strengths, and PuppetMaster's pin and muscle weights. They are the high-end option and cost a physics body per limb. Shipped systems switch to ragdoll on big impulses or falls, wait until the body is nearly still for about 1 s, then blend back to a get-up animation chosen by facing. The blend lasts about 0.25–1 s, or uses inertialization. Research (Zordan 2005) blends physical response into a chosen re-entry motion instead of going limp.

### Cited Findings
- Euphoria (NaturalMotion) — [Wikipedia, Euphoria (software)](https://en.wikipedia.org/wiki/Euphoria_(software))
  - "Dynamic Motion Synthesis … animating 3D characters on-the-fly", based on "a full simulation of the 3D character, including body, muscles and motor" systems.
  - Reactions are synthesized in real time and are "different every time".
  - Rockstar partnered in February 2007. GTA IV was "the first of Rockstar's games to feature Euphoria", followed by Red Dead Redemption, Max Payne 3, GTA V and RDR2 through RAGE ("Euphoria is integrated into the source code of RAGE").
  - Also used in Star Wars: The Force Unleashed and Backbreaker ("generate tackles in real-time"), and Clumsy Ninja on iOS.
  - Licensing ended in 2017.
- Game observations: knocked-off-balance pedestrians stumble and grab nearby objects; in some states reactions are "stiffer, less physically variable, and shorter" and return to canned animation sooner — [gta.wiki (fan wiki)](https://gta.wiki/w/Euphoria)
- Unreal Physical Animation — [Unreal Physics Asset Editor docs](https://dev.epicgames.com/documentation/unreal-engine/physics-asset-editor-in-unreal-engine---tools-and-profiles?lang=en-US); [FPhysicalAnimationData](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/FPhysicalAnimationData); [Python API](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/PhysicalAnimationData)
  - Per-body drive targets with **Orientation Strength**, **Angular Velocity Strength**, **Position Strength** and **Velocity Strength**. These correct orientation, angular-velocity, position and velocity error, i.e. a PD drive toward the animated pose.
  - **Is Local Simulation** chooses local or world-space targets. Position and velocity strength apply only to non-local simulation.
  - Forum reports: very high orientation strength makes bones erratic, and bodies whose parent has no physics body get world-space targets — [Unreal forum](https://forums.unrealengine.com/t/physical-animation-profile-how-to-understand-interface-changes/118453)
- PuppetMaster (Unity active ragdoll by RootMotion):
  - Setting pin weight to 0 everywhere except the pelvis and spine gives a limp but upright ragdoll; muscle spring around 200 and angular pinning keep the facing — [Unity forum](https://discussions.unity.com/t/puppetmaster-advanced-character-physics-tool-released/599766?page=110)
  - State changes go through `BehaviourPuppet.SetState(BehaviourPuppet.State.Unpinned)` — same thread.
  - A stagger behaviour can "re-balance the puppet", and raising "Collision Threshold" cuts collision processing cost but makes reactions jerkier — [RootMotion patch notes](https://rootmotion.freshdesk.com/support/solutions/articles/77000484277-patches); [Unity forum](https://discussions.unity.com/t/puppetmaster-advanced-character-physics-tool-released/599766?page=110)
- Overgrowth ragdoll entry and exit (open-source script) — [Overgrowth aschar.as](https://raw.githubusercontent.com/WolfireGames/overgrowth/main/Data/Scripts/aschar.as)
  - **Entry:**
    - Death sets `_RGDL_LIMP`.
    - Falling below y = −99 calls `Ragdoll(_RGDL_FALL)`.
    - Being hit by a fast ragdoll body (its speed > 3 and relative velocity > 4) goes limp.
    - Impact damage applies only above a hardness of 5.
  - **Recovery:**
    - `_ragdoll_recovery_time = 1.0` s (roll recovery 0.2 s). Then it wakes once `length_squared(avgVelocity) < _auto_wake_vel_threshold (20.0)`, i.e. speed below about 4.5 units/s.
    - The wake mode is stand, flip, roll or fall. Depending on the branch, `ragdoll_fade_speed` is 1.0, 4.0 or 2.0 (fades of ≈1, 0.25 and 0.5 s) and the camera recovery speed 2, 10 or 100. Which value goes with which mode was not extracted.
    - Get-up animations such as `r_standfromfront.anm` are started with a blend parameter of 20.0; the blocked variant uses 200.0.
  - **Settling:** ragdoll damping ramps up as `min(1, ragdoll_static_time·0.5)`, with a static threshold of 0.4, and the ragdoll is frozen once damping reaches 1. A `no_freeze` flag disables freezing "e.g. for active ragdolls".
- Zordan, Majkowska, Chiu & Fast, "Dynamic Response for Motion Capture Animation" (SIGGRAPH 2005, ToG 24(3):697–701) — [SIGGRAPH history](https://history.siggraph.org/?p=113900)
  - Rather than letting characters go "limp and fall to the floor like a 'ragdoll'", it generates a physics response with an actuated model during contact.
  - It selects a re-entry clip from a motion-capture library, moves the character toward it, and blends physical response into the motion-capture data.
- For blending back without evaluating the old pose, inertialization and dead blending (§5) are the engine-level tools — [Unreal docs](https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-blueprint-blend-nodes-in-unreal-engine); [Holden, Dead Blending](https://theorangeduck.com/page/dead-blending)

### Inferences
- **For the rider, keep physics out of the normal case.** The spring and IK layers (§1–5) cover leaning, jolts and flinches.
- **Thrown off** (§3 thresholds):
  - (a) Cheapest: switch to a scripted "tumble" state. Give the root a ballistic or drag trajectory, launched with the mount's velocity plus an impulse. Put the limbs on under-damped springs with an Overgrowth-style flail (≈10° sinusoids at ~3–5 rad/s), and blend in with dead blending over ~0.15–0.2 s.
  - (b) Full physics ragdoll only for the local player's rider, or a small capped set nearby. Make it active (motors toward a protective "brace" pose) when the budget allows.
- **Recovery.** When speed stays under a threshold for ~0.5–1 s (Overgrowth: 1 s and speed² < 20), snapshot the pose and pick a get-up or re-grab by facing (front, back or side). Inertialize into it over ~0.25–1 s.
  - For "re-mount", run the IK grips with weights ramping from 0 to 1 while the root spring pulls toward the saddle, Zordan-style "toward a re-entry clip".
- **Network.** Being thrown off should be a server-confirmed state change (an event), with each client running the cosmetic tumble locally. Ragdoll physics must never decide gameplay. This matches the project's rule that clients only present.

### Gaps
- No primary technical description of Euphoria's behaviours (balance, bracing, catch-fall) was found. The NaturalMotion white paper sits on Scribd and wasn't accessible.
- No source covered Roblox-specific ragdoll or IK APIs (BallSocketConstraint ragdolls, IKControl, Motor6D.Transform) or their cost on phones. Those are presumably covered by a Roblox-specific researcher.
- The units of Overgrowth's `SetAnimation` blend parameter (20.0) aren't stated in the script.

## 7. Cost and level of detail: per-character cost and how to scale many riders on weak hardware

### Takeaway
Spring and two-bone IK maths is tiny: tens of flops and one exp per channel. On console-class CPUs, each animation-sequence evaluation costs ~20 µs and each blend ~10 µs, so procedural layers are cheaper than extra blended clips. Engines scale crowds with a fixed animation time budget (Unreal's default is 1 ms). They throttle low-significance (distant) characters to updates every N frames with interpolation, skip extras, and freeze settled ragdolls. Exact springs are what make low-rate updates safe.

### Cited Findings
- Gears of War 4 on Xbox One — [Bollo 2017](https://history.siggraph.org/wp-content/uploads/2022/09/2017-Talks-Bollo_High-Performance-Animation-in-Gears-of-War-4.pdf)
  - Evaluating one animation sequence takes about 20 µs and a blend about 10 µs.
  - A 1-D blendspace has 150% overhead and a 2-D one 300%.
  - Inertialization costs 12 µs against 30 µs for a crossfade, 60% less.
  - Warp-point traversal was "over twice as fast" as a blendspace approach.
  - Note: the extracted PDF text dropped the "µ" symbol ("12 s"); the units are microseconds by context.
- Unreal's Animation Budget Allocator — [Unreal docs, Animation Budget Allocator](https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-budget-allocator-in-unreal-engine)
  - It caps game-thread animation work at a budget (`a.Budget.BudgetMs`, default 1.0 ms). Per-platform budgets of 1.0, 1.5, 2.0 and 2.5 ms are set by View Distance Quality levels 0–3.
  - When over budget, it ranks components by significance and throttles the least significant:
    - Tick every N frames (`MaxTickRate` 10).
    - Interpolate between updates (`InterpolationMaxRate` 6, `MaxInterpolatedComponents` 16, `InterpolationTickMultiplier` 0.75).
    - Skip "reduced work" extras under budget pressure (factor 1.5; aggressive 2.0; emergency 2.5).
    - Keep an "Always Tick" class.
  - Registering a component disables its own tick and Update Rate Optimization (URO).
- Distance-based significance: from a significance of 1 at distance 1 down to 0 at max distance, and zero beyond max distance — [Unreal Python API, AnimationBudgetAllocatorParameters](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/AnimationBudgetAllocatorParameters) (as summarised by search)
- A third-party guide claims that updating distant characters every 2nd, 4th or 8th frame cuts animation CPU by 50–70% in typical scenes. This is unverified — [MocapOnline guide](https://mocaponline.com/blogs/mocap-news/animation-lod-performance-guide)
- Spring cost:
  - The critical and decay spring variants have no branches. Precomputing `y` and `e^(−y·dt)` across springs with the same halflife and dt gives a large speed-up — [Holden](https://theorangeduck.com/page/spring-roll-call)
  - Juckett's coefficients can be cached per (ω, ζ, Δt) and reused across springs — [Juckett](https://www.ryanjuckett.com/damped-springs/)
- IK cost: FABRIK has "the lowest computational cost" per iteration of the methods tested, and converges in about 15 iterations for large moves (the paper's timings are unoptimised MATLAB) — [FABRIK paper](https://perso.liris.cnrs.fr/alexandre.meyer/teaching/master_charanim/M2_3_video_IK_Procedurale/FABRIK.pdf). Analytic two-bone IK is a fixed handful of `acos`, `cross` and `normalize` operations with no iteration — [Holden, Simple Two Joint IK](https://theorangeduck.com/page/simple-two-joint)
- Ragdoll cost control:
  - Overgrowth ramps damping on static ragdolls and freezes them — [Overgrowth aschar.as](https://raw.githubusercontent.com/WolfireGames/overgrowth/main/Data/Scripts/aschar.as)
  - PuppetMaster recommends raising Collision Threshold to process fewer collisions — [Unity forum](https://discussions.unity.com/t/puppetmaster-advanced-character-physics-tool-released/599766?page=110)
- Dead blending's learned extrapolator costs ~30 µs per frame on a laptop (2 layers × 128 units), against near-zero for the analytic versions — [Holden, Dead Blending](https://theorangeduck.com/page/dead-blending)

### Inferences
- **Per-rider budget (estimate, not measured).**
  - About 10–16 scalar spring channels (torso pitch/roll/yaw, chest, head pitch/roll/yaw, two arm-swing pairs, root follow), each needing one `exp`, or one shared per halflife, and ~10 multiply-adds.
  - Plus 4 two-bone IK solves (~4 `acos`, 6 `normalize`, 4 `cross` each) and one weighted look rotation split.
  - That is roughly 300–600 arithmetic ops per rider per frame. Interpreted Luau on a low-end phone might plausibly take ~20–60 µs, before the cost of writing CFrames or Motor6D transforms to the engine, which is likely the larger cost.
  - This needs a real-device measurement (p95) before any claim, per the project's rules.
- **LOD tiers for 10–20 riders.**
  - Tier 0: the local player's rider, every frame, full stack.
  - Tier 1: on-screen riders within ~40 studs, every frame, or every second frame at 60 fps. Full springs, IK on hands only, legs from a pre-sized pose.
  - Tier 2: mid distance, 10–15 Hz. Exact springs stepped with the large dt (stable by construction), grips IK'd, CFrames interpolated in between, or simply not.
  - Tier 3: far or off-screen, frozen in the seated base pose rigidly attached to the mount, with the response layer off.
  - When a rider changes tier, inertialize the pose difference rather than snapping.
- **Share work.** Compute one set of spring coefficients per (halflife, dt) per frame for all riders, as Holden and Juckett suggest. Compute the mount's local acceleration once per mount, where it may already exist for the shark's own swim body.
- **Ragdolls.** At most one or two concurrent full ragdolls (the local player's first), the rest scripted tumbles. Freeze settled bodies (Overgrowth) and remove them after the get-up.

### Gaps
- No published per-frame cost figures were found for these techniques in Luau or on mobile devices. The estimates above are unmeasured and need a phone profile.
- Unreal's URO internals (per-LOD frame skipping and interpolation settings) were not documented on the pages read.

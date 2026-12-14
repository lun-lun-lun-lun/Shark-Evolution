# Roblox avatar rigs, scaling and script-driven animation (for riders), as of November 2026

Research date: 2026-11-08. Every Roblox Creator Hub reference page cited below was read as raw Markdown (`<page>.md`) on 2026-11-08; those pages carry `last_updated: 2026-11-06`. DevForum dates are the post dates. "Community" marks non-staff forum posts. "Folklore" marks values or rules that are widely repeated but that I could not find in a primary source.

## 1. R6 and R15 rig structure, joints, pivots, body scale, and measuring a built rig

### Takeaway
An R15 rig is 15 body parts plus `HumanoidRootPart`, joined by 15 joints. The engine builds each joint from a pair of same-named `<Joint>RigAttachment`s, so the attachment CFrames *are* C0/C1 and give the rig's true, already-scaled geometry. Since the Avatar Joint Upgrade (live January 2026; the docs now call it the default for new experiences), R15 *player* characters get `AnimationConstraint` + `BallSocketConstraint` joints instead of `Motor6D`s. R6 keeps its 6 Motor6Ds and fixed sizes. Code that measures or poses riders has to handle both joint classes, find joints by name, and read attachments rather than assume sizes.

### Cited Findings
**R15 parts and hierarchy**
- The 15 R15 body parts are Head, UpperTorso, LowerTorso, Left/Right UpperArm, LowerArm, Hand, and Left/Right UpperLeg, LowerLeg, Foot. Hierarchy: `Root > HumanoidRootNode > LowerTorso`. LowerTorso is the parent of UpperTorso, LeftUpperLeg and RightUpperLeg. UpperTorso is the parent of Head ("base of the neck"), LeftUpperArm and RightUpperArm. Each arm runs UpperArm > LowerArm > Hand, and each leg UpperLeg > LowerLeg > Foot. "Root and LowerTorso must be at 0, 0, 0." — [Character body specifications](https://create.roblox.com/docs/avatar/character-bodies/specifications)
- "There are 15 required poseable joints for standard R15 rigs, but you can add up to 37 additional joints for advanced R15 rigs." The optional ones: Spine, Chest, HeadBase, Left/RightClavicle, 3 phalanges × 5 fingers per hand (e.g. `LeftHandThumb1`), and Left/RightToeBase. — [Characters](https://create.roblox.com/docs/characters); [Character body specifications](https://create.roblox.com/docs/avatar/character-bodies/specifications)
- `HumanoidRigDescription` "Stores the joint mapping, reference T-pose and per-joint properties for a bipedal Humanoid character rig. Each of the 22 joints in the rig hierarchy can reference an Instance (typically a Motor6D, AnimationConstraint or Bone)", with per-joint `…RangeMin/…RangeMax`, `…Size` and `…TposeAdjustment` (e.g. `LeftHip`, `LeftKnee`, `LeftAnkle`, `LeftShoulder`, `LeftElbow`, `LeftWrist`, `Chest`, `HeadBase`, `LeftClavicle`, `LeftToeBase`). It "Supports both R6 (6-joint) and R15 (15-joint) rig subsets". — [HumanoidRigDescription](https://create.roblox.com/docs/reference/engine/classes/HumanoidRigDescription)

**How joints are built (the naming rule)**
- `Humanoid:BuildRigFromAttachments()`: "Starting from the humanoid's RootPart, this method collects all Attachments parented in the current part whose name ends with RigAttachment. It then searches for a matching attachment in the character that shares the same name… Using those two attachments, a Motor6D joint is generated based on the parts associated with the two attachments and the CFrame of the attachments." It "also scales the character and sets body colors." — [Humanoid](https://create.roblox.com/docs/reference/engine/classes/Humanoid)
- The docs' "Lua Port of BuildRigFromAttachments (AvatarJointUpgrade path)" names each joint `attachmentName:sub(1, #attachmentName - #"RigAttachment")`, so `LeftHipRigAttachment` gives a joint named `LeftHip`. The joint is parented to the part holding `Attachment1` (the child part). It creates `AnimationConstraint` with `IsKinematic = true`, `Attachment0` = the parent part's attachment and `Attachment1` = the child part's. Bones may hold deeper RigAttachments that override the part-level ones for the Advanced R15 skeleton. — [Humanoid](https://create.roblox.com/docs/reference/engine/classes/Humanoid)
- In the docs' "R15 Package Importer" sample, `HumanoidRootPart` is `Size = Vector3.new(2, 2, 1)`, `Transparency = 1`, with a `RootRigAttachment`. The head carries `NeckRigAttachment` at `(0, -0.5, 0)` and `FaceCenterAttachment`, `FaceFrontAttachment (0,0,-0.6)`, `HairAttachment (0,0.6,0)` and `HatAttachment (0,0.6,0)`. — [Humanoid](https://create.roblox.com/docs/reference/engine/classes/Humanoid)
- Accessory attachments per part, as authored (`_Att` suffix in the modelling tool): Head has FaceCenter, FaceFront, Hat and Hair. UpperTorso has LeftCollar, RightCollar, Neck, BodyBack and BodyFront. LowerTorso has Root ("Must be at 0, 0, 0"), WaistFront, WaistBack and WaistCenter. The upper arms have Left/RightShoulder, the hands Left/RightGrip ("orient perpendicular to the lower arm bone"), and the feet Left/RightFoot. — [Character body specifications](https://create.roblox.com/docs/avatar/character-bodies/specifications)
- Motor6D `ChildName`/`ParentName` mirror Part1/Part0 names. "The animation system uses this name to match the joint against the corresponding pose channel in an animation, so a rig's part names must line up with the names authored in its animations." — [Motor6D](https://create.roblox.com/docs/reference/engine/classes/Motor6D)

**C0 / C1 / Transform convention**
- Formula, from a staff engineering post of 2020-04-16 (live 2020-04-21): "Part0.CFrame * C0 * Transform == Part1.CFrame * C1". Transform's direction is fixed to Part0→Part1, whichever part is the assembly root. Motor6Ds created by Humanoid auto-rigging or `BuildRigFromAttachments` were unaffected by that change. — [[Live] Changes to Motor6D.Transform and Motor.CurrentAngle](https://devforum.roblox.com/t/live-changes-to-motor6dtransform-and-motorcurrentangle/526807)
- On `AnimationConstraint`, "C0, C1, Part0, Part1: These properties exist on AnimationConstraint as read-only aliases for backwards compatibility. They map to Attachment0.CFrame, Attachment1.CFrame, Attachment0.Parent, and Attachment1.Parent respectively. Do not attempt to write to them." Also: "Do not modify RigAttachment.CFrame directly — this disrupts animation retargeting and causes performance issues." — [AnimationConstraint](https://create.roblox.com/docs/reference/engine/classes/AnimationConstraint)
- The DevForum posts go further than the docs: "Setting C0, C1, Part0, or Part1 properties will error. AnimationConstraints use Attachments instead." — [[Studio Beta] Avatar Joint Upgrade (2024-11-19)](https://devforum.roblox.com/t/studio-beta-avatar-joint-upgrade-enabling-physically-simulated-characters/3266099); [Avatar Joint Upgrade … is now live (2026-01-26)](https://devforum.roblox.com/t/avatar-joint-upgrade-for-physically-simulated-character-movement-is-now-live/4298561)

**Avatar Joint Upgrade (AJU): what spawns now**
- "When disabled, avatars spawn with legacy Motor6Ds connecting their limbs. When enabled, avatars spawn with AnimationConstraints and BallSocketConstraints connecting their limbs." — [StarterPlayer.AvatarJointUpgrade](https://create.roblox.com/docs/reference/engine/classes/StarterPlayer)
- Motor6D summary: "Superseded by AnimationConstraint for avatar/character rigs. Motor6D is no longer used by default for player characters when AvatarJointUpgrade is enabled." Also: "R15 player characters spawn with AnimationConstraints instead of Motor6Ds when AvatarJointUpgrade is enabled (the default for new experiences). Code that assumes character joints are Motor6Ds — such as `character:FindFirstChildOfClass("Motor6D")` or `joint:IsA("Motor6D")` — will not find joints on upgraded characters." — [Motor6D](https://create.roblox.com/docs/reference/engine/classes/Motor6D)
- Migration advice: use `:FindFirstChildWhichIsA("AnimationConstraint")`. "For code that must support both old and new rigs, check for AnimationConstraint first, then fall back to Motor6D." `animConstraint:IsA("Motor6D")` returns `false`. — [AnimationConstraint](https://create.roblox.com/docs/reference/engine/classes/AnimationConstraint)
- The beta post (2024-11-19) says each Motor6D is replaced by a `BallSocketConstraint` (cone limits), an `AnimationConstraint` and, on some parts only, a `NoCollisionConstraint`. "Upgraded joints are added only in the Player spawning flow for now… Existing NPCs are not upgraded." — [[Studio Beta] Avatar Joint Upgrade](https://devforum.roblox.com/t/studio-beta-avatar-joint-upgrade-enabling-physically-simulated-characters/3266099)
- The live post (2026-01-26, signed Roblox Physics Team) says upgraded joints apply to characters from "the player spawning and HumanoidDescription flows, not to existing NPCs". Rollout: Phase 1 means `Default` maps to `Disabled`, and creators opt in with `Enabled`. Phase 2, targeted for "the second half of 2026", maps `Default` to `Enabled`; it is a breaking change, reverted with `Disabled`. In Phase 3 the property is removed, with no ETA. "The AvatarJointUpgrade does not affect R6 characters." — [AJU is now live](https://devforum.roblox.com/t/avatar-joint-upgrade-for-physically-simulated-character-movement-is-now-live/4298561)
- These conflict on timing. On 2026-11-06 the docs call AJU "the default for new experiences", while the January 2026 post put Phase 2 in H2 2026 with no fixed date. I found no post confirming that Phase 2 has happened. A "Phase 2 Rollout & Updated Migration Recommendations" topic is linked from the live post, but I could not read it. — [Motor6D](https://create.roblox.com/docs/reference/engine/classes/Motor6D); [AJU is now live](https://devforum.roblox.com/t/avatar-joint-upgrade-for-physically-simulated-character-movement-is-now-live/4298561)

**R6**
- R6 is "the legacy R6 character rig". `Humanoid.RigType` is `Enum.HumanoidRigType.R6` (0) or `R15` (1). A wrong RigType kills the Humanoid "because the expected Torso or UpperTorso part isn't connected to the Head". — [HumanoidRigType](https://create.roblox.com/docs/reference/engine/enums/HumanoidRigType); [Humanoid](https://create.roblox.com/docs/reference/engine/classes/Humanoid)
- R6 parts: Head, Torso, Left Arm, Right Arm, Left Leg, Right Leg, HumanoidRootPart. Joints: `RootJoint` (HumanoidRootPart→Torso), and `Neck`, `Left Shoulder`, `Right Shoulder`, `Left Hip`, `Right Hip`, all inside Torso with Part0 = Torso. This is folklore: I did not find the full list in a Roblox doc, though it matches the "R6 (6-joint)" subset in HumanoidRigDescription. A search-result summary quotes a community post saying "the 'Neck' joint is inside the 'Torso' limb for R6 avatar rigs". I did not open the thread, so which one it is, among the candidates linked, is uncertain. — [HumanoidRigDescription](https://create.roblox.com/docs/reference/engine/classes/HumanoidRigDescription); candidate threads: [Neck C0 not working on R6](https://devforum.roblox.com/t/neck-c0-not-working-on-r6-but-working-fine-on-r15/1891903), [How to rotate head (motor6d)…](https://devforum.roblox.com/t/how-to-rotate-head-motor6d-away-from-camera-within-a-180-degree-range/1543483)
- R6 default C0 values are folklore. Search-result summaries (threads not opened) describe a community script resetting the right shoulder to `CFrame.new(1, 0.5, 0, 0, 0, 1, 0, 1, -0, -1, 0, 0)`, and a custom-rig script setting Left Hip `C0` to `(-1, -1, 0)` and `C1` to `(-0.5, 1, 0)`, with the Right Hip mirrored. No Roblox page lists the defaults. Forum threads read them at runtime as a baseline, and so should we. — candidate threads: [How to make arm follow mouse](https://devforum.roblox.com/t/how-to-make-arm-follow-mouse/998610?page=2), [What is C0 and C1 and how can i use them?](https://devforum.roblox.com/t/what-is-c0-and-c1-and-how-can-i-use-them/1586436)
- Body-scale values do not change R6: "This doesn't affect R6 body types." — [Character appearance](https://create.roblox.com/docs/characters/appearance)
- `Workspace.AvatarUnificationMode` (enum `Default`=0, which currently behaves as `Disabled`; `Disabled`=1; `Enabled`=2) is "Only relevant when the experience's avatar type is R6". The enum page contradicts itself. Its description says "R15 avatars joining an R6 experience receive adapter parts, invisible MeshParts with R6-compatible names welded to their corresponding R15 parts", but its `Enabled` row says "R6 avatars joining an R6 experience receive invisible R15 adapter MeshParts welded to their R6-named joints". — [AvatarUnificationMode](https://create.roblox.com/docs/reference/engine/enums/AvatarUnificationMode); [Workspace](https://create.roblox.com/docs/reference/engine/classes/Workspace)

**Body scale: values, ranges, and how joints move**
- The Humanoid has six child scale `NumberValue`s: `BodyDepthScale`, `BodyHeightScale`, `BodyProportionScale`, `BodyTypeScale`, `BodyWidthScale`, `HeadScale`. "Changing the value of any of these causes the character's body parts and accessories to change size, but only if AutomaticScalingEnabled is true." — [Humanoid.AutomaticScalingEnabled](https://create.roblox.com/docs/reference/engine/classes/Humanoid)
- HumanoidDescription mapping: `HeightScale`→`BodyHeightScale`, `WidthScale`→`BodyWidthScale` and `DepthScale`→`BodyDepthScale` ("as well as all accessories not attached to its head"). `HeadScale`→`HeadScale` (head plus head accessories). `BodyTypeScale` interpolates "from the standard R15 body shape (0) to a taller and more slender body type (1). Values outside the range of 0 to 1 are clamped", and at 0 "the ProportionScale property has no effect". `ProportionScale`→`BodyProportionScale` "determines how wide (0) or narrow (1)", clamped to 0–1. — [HumanoidDescription](https://create.roblox.com/docs/reference/engine/classes/HumanoidDescription)
- Rescaling as described in a community spec (MaximumADHD, 2018-11-11, updated 2019-04-23; not staff-labelled):
  - Four tables (`R15_TO_RTHRO_NORMAL`, `R15_TO_RTHRO_SLENDER`, `RTHRO_NORMAL_TO_R15`, `RTHRO_SLENDER_TO_R15`) map part name to a Vector3 scale, e.g. `LeftUpperLeg` R15→Rthro Normal `(1.023, 1.506, 1.023)` and Head Rthro Normal→R15 `(1.6, 1.6, 1.6)`.
  - Parts carry `OriginalSize` (Vector3Value) and an `AvatarPartScaleType` StringValue (`"ProportionsNormal"` / `"ProportionsSlender"`, otherwise Classic). Attachments carry `OriginalPosition` (Vector3Value), "used to scale attachment offsets with their part".
  - The blend is `scaleProportions = scaleNormal:Lerp(scaleSlender, BodyProportionScale)`, then `scaleBodyType = scaleR15:Lerp(scaleProportions, BodyTypeScale)`. The head gets `× HeadScale`; other parts get `× Vector3(BodyWidthScale, BodyHeightScale, BodyDepthScale)`.
  - A 2018 reply says the reverse tables "are not the reciprocals".
  - Treat it as a historical description; current behaviour is unverified. — [Rthro Scaling Specification](https://devforum.roblox.com/t/rthro-scaling-specification/199611)
- HipHeight: "For R15 rigs, a suitable hip height is preset to ensure the height of the RootPart is correct. The height of the legs is not used." R15 height is `Height = (0.5 * RootPart.Size.Y) + HipHeight`. For R6, HipHeight "describes a relative offset", and height is `Height = LeftLeg.Size.Y + (0.5 * RootPart.Size.Y) + HipHeight`. — [Humanoid.HipHeight](https://create.roblox.com/docs/reference/engine/classes/Humanoid)
- Real-world sizes: "classic style avatars are around 5 studs tall. More humanoid style proportions are around 6 to 6.5 studs." Avatar Settings can force a **Custom Scale** (absolute height range in studs) or a **Custom Build** (limits on body type, height, width, head size, proportions). — [Avatar Settings](https://create.roblox.com/docs/studio/avatar-settings)
- Marketplace body limits (studs, W/L/D): the total body ranges from at least 1.0/4.0/0.5 to at most 8.0/10.0/4.0. Arm and leg maxima are 4.0/4.5/4.0. Body scales are Normal (Rthro), Slender (Rthro Narrow) and Classic (Default). — [Character body specifications](https://create.roblox.com/docs/avatar/character-bodies/specifications)
- One bug report says fallback-avatar defaults are now `BodyProportionScale = 1` and `BodyTypeScale = 0.3` (taken from the search summary; I did not open the thread). — [Player 0's Avatar Fallback HumanoidDescription…](https://devforum.roblox.com/t/player-0s-avatar-fallback-humanoiddescription-has-wrong-bodyproportionscale-and-bodytypescale/3841244)
- `IKControl:GetChainLength()` "Returns the total chain length in studs, or 0 if invalid". `GetNodeWorldCFrame(index)` returns each node's world CFrame, indexed from 1 at ChainRoot to EndEffector. This is a documented way to measure a limb. — [IKControl](https://create.roblox.com/docs/reference/engine/classes/IKControl)

### Inferences
- R15 joint table, from the naming rule and hierarchy above. Each joint lives in Part1, and both parts hold `<Name>RigAttachment`.

  | Joint | Part0 → Part1 |
  |---|---|
  | `Root` | HumanoidRootPart → LowerTorso |
  | `Waist` | LowerTorso → UpperTorso |
  | `Neck` | UpperTorso → Head |
  | `LeftShoulder`, `RightShoulder` | UpperTorso → UpperArm |
  | `LeftElbow`, `RightElbow` | UpperArm → LowerArm |
  | `LeftWrist`, `RightWrist` | LowerArm → Hand |
  | `LeftHip`, `RightHip` | LowerTorso → UpperLeg |
  | `LeftKnee`, `RightKnee` | UpperLeg → LowerLeg |
  | `LeftAnkle`, `RightAnkle` | LowerLeg → Foot |

  The pivot of each joint in world space is `Part0.CFrame * Attachment0.CFrame`, which equals `Part1.CFrame * Attachment1.CFrame` at the rest pose.
- Measuring any built R15 rig, whatever its scale or Rthro type: scaling moves the attachments, so read the rig's *current* attachment positions after `CharacterAppearanceLoaded` or `ApplyDescriptionAsync` returns, not tables.
  - Thigh: `(UpperLeg.LeftHipRigAttachment.Position - UpperLeg.LeftKneeRigAttachment.Position).Magnitude`.
  - Shin: the knee-to-ankle distance in LowerLeg.
  - Hip width: `(LowerTorso.LeftHipRigAttachment.Position - LowerTorso.RightHipRigAttachment.Position).Magnitude`.
  - Ankle to sole: about `Foot.LeftAnkleRigAttachment.Position.Y + Foot.Size.Y/2`. Mesh feet vary, so a raycast or the bounding box is safer.
  - Arm reach: shoulder→elbow, plus elbow→wrist, plus wrist→`LeftGripAttachment`.
  - Pelvis frames for a saddle: LowerTorso's `RootRigAttachment` (at 0,0,0) or `WaistCenterAttachment`. Hands for reins: `Left/RightGripAttachment`. Feet for stirrups: `Left/RightFootAttachment`.
  - On AJU rigs the same numbers come from `joint.Attachment0/Attachment1`. On Motor6D rigs they come from `C0/C1`, which equal the attachment CFrames when built by `BuildRigFromAttachments`.
- R6 has a fixed 5-stud body that body scale does not change. If the folklore C0/C1 values are right, the hip pivots sit at the Torso's bottom outer corners (x = ±1) rather than over each leg's centre. Sitting poses therefore rotate the legs about their outer top edges. Read the joints at runtime to confirm.
- In R6 experiences with AvatarUnificationMode enabled, an "R6" character may contain extra adapter MeshParts. Rider code should not count parts or assume `Torso` is the only body part.

### Gaps
- No primary source gives the default R6 Motor6D C0/C1 values or the default blocky R15 attachment positions and part sizes. Read them in Studio.
- The current (2026) Humanoid scaling formula and tables are not in the docs. The 2018 community spec may be out of date.
- Whether models built by `Players:CreateHumanoidModelFromDescriptionAsync` get AnimationConstraints is unclear: the beta post says only the spawn flow does, the live post says spawning *and* HumanoidDescription flows. Test with AJU on and off.
- Whether Phase 2 of AJU (Default → Enabled) has shipped as of November 2026 is not confirmed.

## 2. Motor6D / AnimationConstraint / Bone Transform: when to write it, how the Animator interacts, anchoring, and 2024–2026 changes

### Takeaway
Within a frame, the Animator writes every animated joint's `Transform` between `RunService.PreAnimation` and `RunService.PreSimulation`. The engine then applies all Transforms "as a batch in a parallel job after RunService.PreSimulation, immediately before physics steps". So procedural poses go in `PreSimulation` (the old `Stepped`): multiply into `Transform` to layer on top of tracks, or overwrite it to replace them. Skip the write when `Animator.EvaluationThrottled` is true. `Transform` is not replicated, so every client must compute other riders' procedural poses itself. Since 2024 the big changes are the Avatar Joint Upgrade (AnimationConstraint), Animation Graphs (full release 2026-07-15), animation retargeting and Adaptive Animation, the Character Controller Library beta, and SLIM avatars. None of these adds a dedicated procedural-pose API.

### Cited Findings
**Timing and formula**
- "The Transform property determines the offset between these parts. This can be set manually using RunService.PreSimulation or through an Animator." — [Motor6D](https://create.roblox.com/docs/reference/engine/classes/Motor6D)
- "Motor6D transforms are not applied immediately, unlike updating C0 and C1, but rather as a batch in a parallel job after RunService.PreSimulation, immediately before physics steps. The deferred batch update is much more efficient than many immediate updates. If the Motor6D is part of an animated model with an Animator, then Motor6D.Transform will usually be overwritten every frame by the Animator after RunService.PreAnimation and before RunService.PreSimulation." — [Motor6D](https://create.roblox.com/docs/reference/engine/classes/Motor6D)
- `Motor6D.Transform` is tagged Hidden, "Not Replicated", ReadSafe, `simulationAccess: true`. — [Motor6D](https://create.roblox.com/docs/reference/engine/classes/Motor6D)
- AnimationConstraint `Transform` "Works identically to Motor6D.Transform — the … multiplying into Transform during RunService.PreSimulation, which stacks with active animation tracks without breaking retargeting". Its transforms are also "applied … as a batch in a parallel job after" PreSimulation. Doc example:
  ```lua
  RunService.PreSimulation:Connect(function()
      if not animator.EvaluationThrottled then
          neck.Transform = computeNeckRotation() * neck.Transform
      end
  end)
  ```
  The "Before (Motor6D)" pattern it replaces wrote `neck.C0 = originalC0 * computeNeckRotation()` in `RenderStepped`. — [AnimationConstraint](https://create.roblox.com/docs/reference/engine/classes/AnimationConstraint)
- Staff post, 2020: with an Animator, "Changes made any other time will be overwritten before they can take effect". Without an Animator, Stepped "is still the most appropriate place". Animating C0/C1 "is measurably more expensive". If you aren't using Transform at all, a Weld "has the same effect with less overhead". Also: "This deferred update behavior makes modifying Transform very cheap compared to updating C0 or C1 of a Motor6D or any other kind of Weld-like joint". — [[Live] Changes to Motor6D.Transform and Motor.CurrentAngle](https://devforum.roblox.com/t/live-changes-to-motor6dtransform-and-motorcurrentangle/526807)
- Roblox's performance guide: "For custom procedural animations, don't update the JointInstance.C0 and JointInstance.C1 properties. Instead, update the Motor6D.Transform property." — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- `Animator.EvaluationThrottled`: "indicates whether animation evaluation was throttled (skipped) on this frame. When true, the Animator reused the pose from the previous frame… if evaluation was throttled, applying procedural offsets would fight the stale pose and should be skipped". — [Animator](https://create.roblox.com/docs/reference/engine/classes/Animator)
- AnimationConstraint replication advice: "Instead of setting C0 on the server, use client-side animation evaluation and synchronize data through custom Attributes or UnreliableRemoteEvent". — [AnimationConstraint](https://create.roblox.com/docs/reference/engine/classes/AnimationConstraint)

**AnimationConstraint properties**
- `IsKinematic` defaults to `true`, which is "equivalent to Motor6D". When `false`, forces and torques capped by `MaxForce`/`MaxTorque` drive the parts.
- `LinearStrength` and `AngularStrength` are normalized natural frequencies (`= f / 60`). The default 1 means 60 Hz, and values "significantly greater than 1" may destabilise the simulation.
- `LinearDamping` and `AngularDamping` are damping ratios ζ, where 1 is critical. A constraint at the root of a multi-body chain "may still exhibit low-frequency oscillation". — [AnimationConstraint](https://create.roblox.com/docs/reference/engine/classes/AnimationConstraint)
- AJU performance (beta post): "the base joint upgrade has little to no effect on performance". Kinematic mode is "slightly better than Motor6Ds", and the extra instances add about 2% to average avatar memory. BallSocketConstraint limits now apply to IKControls, so a LookAt IKControl no longer twists the neck 180°. — [[Studio Beta] Avatar Joint Upgrade](https://devforum.roblox.com/t/studio-beta-avatar-joint-upgrade-enabling-physically-simulated-characters/3266099)
- AJU known issue: other players' characters can show "choppy physics replication" because "animations and simulated parts update on different timelines". — [AJU is now live](https://devforum.roblox.com/t/avatar-joint-upgrade-for-physically-simulated-character-movement-is-now-live/4298561)
- Community threads report AJU problems; I have the titles only. "If using the Avatar Joint Update, the arms of avatars lag behind while rotating using shiftlock", "AvatarJointUpgrade resetting arm joint CFrame" and "Avatar spawning issues with AvatarJointUpgrade enabled". — [arms lag](https://devforum.roblox.com/t/if-using-the-avatar-joint-update-the-arms-of-avatars-lag-behind-while-rotating-using-shiftlock/3767738); [resetting arm joint](https://devforum.roblox.com/t/avatarjointupgrade-resetting-arm-joint-cframe/3456773); [spawning issues](https://devforum.roblox.com/t/avatar-spawning-issues-with-avatarjointupgrade-enabled/4783193)
- `StarterPlayer.ClassicDeath` (added May 2025): when disabled, characters spawn with `BreakJointsOnDeath = false` and ragdoll on death. — [StarterPlayer](https://create.roblox.com/docs/reference/engine/classes/StarterPlayer); [[Studio Beta] AJU](https://devforum.roblox.com/t/studio-beta-avatar-joint-upgrade-enabling-physically-simulated-characters/3266099)

**Bones (skinned meshes)**
- `Bone.Transform` "sets the current animated offset of the bone relative to its CFrame". It is "set by Roblox when animations on skinned meshes are played" and "you can use the Bone.Transform property in the same way as Motor6D.Transform". Bones are "not replicated or serialized". `TransformedWorldCFrame` is the bone's CFrame plus its animated offset in world space. — [Bone](https://create.roblox.com/docs/reference/engine/classes/Bone)
- Dynamic heads: an animatable head is "Skinned MeshPart instance for the head geometry with an internal rig", plus a `FaceControls` instance (FACS properties, 0 to 1) "that drives the internal rig", plus a `WrapTarget` cage. — [FaceControls](https://create.roblox.com/docs/reference/engine/classes/FaceControls)

**Other 2024–2026 changes**
- **Animation Graphs.** Full release on 2026-07-15: "Animation Graphs are now available for all games".
  - Nodes: Clip, Sequence, Random Sequence, Blend1D, Blend2D, Select, Priority Select, Mask, Over, Add, Subtract.
  - Parameters are set with `animationTrack:SetParameter("WalkSpeed", 16)`. "Graphs and their parameters replicate automatically in both Server and non-Server Authority modes."
  - No IK or procedural nodes were announced. A community "Yes!" in the comments is not official. — [[Full Release] Animation Graphs](https://devforum.roblox.com/t/full-release-animation-graphs-create-complex-character-motion-visually/4739840)
  - `AnimationTrack:GetParameter/SetParameter/GetParameterDefaults`: "Parameters are used to drive inputs on animation graph nodes." Non-finite values become 0 with a warning. — [AnimationTrack](https://create.roblox.com/docs/reference/engine/classes/AnimationTrack)
  - Third-party summaries put the Studio beta in the week of 2026-03-30 to 04-03. — [Weekly Recap: March 30 – April 3, 2026 (search result)](https://devforum.roblox.com/t/weekly-recap-march-30-april-3-2026/4556766)
  - The docs index lists "Graph Editor state machines" and "Graph Editor expressions" pages. — [docs index](https://create.roblox.com/docs/llms.txt)
- **Retargeting.** `Workspace.Retargeting` takes an `AnimatorRetargetingMode`: `Default` ("opt-in initially but subject to change"), `Disabled` ("animations play exactly as authored") or `Enabled` ("the Animator adapts animations to the character's body proportions"). — [AnimatorRetargetingMode](https://create.roblox.com/docs/reference/engine/enums/AnimatorRetargetingMode); [Workspace](https://create.roblox.com/docs/reference/engine/classes/Workspace)
- **Adaptive Animation.** It maps custom rigs to the standard skeleton through `HumanoidRigDescription`/`DigitsRigDescription`, "requires at least 15 of your character's joints to map", after which a character "can playback any R15 animation". — [Adaptive Animation](https://create.roblox.com/docs/characters/adaptive-animation)
- **Character Controller Library (beta).** It "replaces rigid Humanoid state machines with a flexible, extensible system". It is opt-in through Avatar Settings > Movement > Abilities, and selected by `StarterPlayer.LuaCharacterController` (`CharacterControlMode`: `Default`, `Legacy`, `NoCharacterController`, `LuaCharacterController`). — [Character Controller Library](https://create.roblox.com/docs/characters/character-controller-library); [StarterPlayer](https://create.roblox.com/docs/reference/engine/classes/StarterPlayer)
- **No default PlayerModule.** `StarterPlayer.CreateDefaultPlayerModule` is visible only when `Workspace.PlayerScriptsUseInputActionSystem` is on. Set to `false`, "the default camera and control scripts will not be added to the place". — [StarterPlayer](https://create.roblox.com/docs/reference/engine/classes/StarterPlayer)

**Anchored roots (community, conflicting)**
- One reply says "you can't make a rig that's anchored and play an animation on it". The poster's fix was to weld an anchored part to the unanchored rig's HumanoidRootPart (2025-04). — [Animation doesn't play on rig when anchored](https://devforum.roblox.com/t/animation-doesnt-play-on-rig-when-anchored/3601997)
- Another 2025 thread suggests "just anchor its humanoid root part", and also welding to a part, so that "the npc can't be moved all while still being able to play animations!" — [How to anchor npc but still allow animations to play?](https://devforum.roblox.com/t/how-to-anchor-npc-but-still-allow-animations-to-play/3685333)
- A 2022 staff post on throttling: "the position of PrimaryPart is what's used to calculate LODs". — [Updates to Animation Throttling](https://devforum.roblox.com/t/updates-to-animation-throttling/1672224)

### Inferences
- Pose order for a rider on any client:
  1. `PreAnimation`: optionally adjust tracks.
  2. The Animator writes `Transform`.
  3. `PreSimulation`: our code writes `Transform`, either `offset * joint.Transform` to layer or `pose` to override.
  4. The engine applies all joints in parallel, then physics runs.
  5. `PreRender`: the camera reads the result.

  Writes made in `PreRender`/`RenderStepped` are overwritten before they apply, so they never show on an animated rig.
- Solving for a target is the formula rearranged: `Part1.CFrame = Part0.CFrame * C0 * Transform * C1:Inverse()`, so `Transform = C0:Inverse() * Part0.CFrame:Inverse() * desiredPart1CFrame * C1`. On AJU rigs, C0/C1 are `Attachment0.CFrame`/`Attachment1.CFrame`. Writing the root joint's Transform (HumanoidRootPart→LowerTorso) moves the whole body relative to the root.
- `Transform` does not replicate and procedural writes are client-local, so other players see a rider's procedural pose only if their own clients run the same pose code. The inputs are replicated creature state plus a few attributes: rider userId, seat id, lean amount. AnimationTracks played on a player's own character from its client do replicate (section 4); procedural offsets do not.
- Anchoring is not documented anywhere. The common pattern is an unanchored rig welded (Weld or RigidConstraint) to an anchored or physics-driven carrier. It is consistent with the docs' advice to keep physics-free attachment outside the avatar hierarchy (section 6). Anchoring only HumanoidRootPart is reported to work by some posters and not others, so test it in Studio before relying on it.
- An AJU rig with `IsKinematic = true` behaves like a Motor6D rig for Transform writes. Leave `IsKinematic` alone for riders, so physics never drives the limbs. Consider disabling the `BallSocketConstraint`s only if IK limits get in the way.

### Gaps
- Whether the Animator writes `Transform` for joints that no playing track touches (resetting them to identity) or leaves them alone is not documented. It decides whether an "absolute" procedural pose must be rewritten every frame. It almost certainly must, but test.
- No official per-frame CPU cost for the deferred Transform apply job, per joint or per rig.
- Whether `Workspace.Retargeting = Enabled` also changes how procedural Transforms combine with retargeted tracks is undocumented.
- No official statement on whether joints on an anchored HumanoidRootPart still apply Transforms.

## 3. IKControl: types, properties, R6 vs R15, cost and known problems

### Takeaway
`IKControl` is an engine IK solver in the animation system (`memory_category: Animation`). It must be a child of a `Humanoid` or `AnimationController` with an `Animator`, and it overrides animation for every part between `ChainRoot` and `EndEffector`. It has four types (Transform, Position, Rotation, LookAt), plus `Weight`, `SmoothTime` (a critically-damped spring, 0.05 s default), `Priority` and an optional `Pole`. Automatic pole behaviour exists only for the R15 arm and leg chains. Physics constraints (and so AJU's BallSocketConstraints) act as joint limits by default. No official per-frame cost has been published.

### Cited Findings
- Parenting and required properties: "IKControls must be a child of a Humanoid or AnimationController with an Animator and have all of their required properties set properly, otherwise they don't have any effect. The required properties are Type, EndEffector, Target, ChainRoot." "IKControl will override the animation for all the parts between the ChainRoot and the EndEffector." — [IKControl](https://create.roblox.com/docs/reference/engine/classes/IKControl)
- Types (`Enum.IKControlType`):
  - `Transform` (0, the default) "is a full 6-DoF constraint".
  - `Position` (1) aligns position only.
  - `Rotation` (2) aligns rotation only.
  - `LookAt` (3) "Moves and orients the whole chain to make the forward axis on the EndEffector point at a position in the world specified by Target". — [IKControlType](https://create.roblox.com/docs/reference/engine/enums/IKControlType)
- `ChainRoot`: given LeftHand as EndEffector and LeftUpperArm as ChainRoot, "the control moves 3 parts". "Avoid setting ChainRoot as the actual root of the character because that produces unrealistic results." — [IKControl](https://create.roblox.com/docs/reference/engine/classes/IKControl)
- `EndEffector` "can be a BasePart on a character, that has a Motor6D as its child, a Motor6D directly, a Bone, or a Attachment. The pivot of the selected EndEffector moves to the Target". An Attachment can serve as the end effector to pick the reaching point. — [IKControl](https://create.roblox.com/docs/reference/engine/classes/IKControl)
- `Offset` and `EndEffectorOffset` both default to identity. `Offset` "can be animated to create procedural animations such as typing on a keyboard", and `EndEffectorOffset` picks which axis points at the Target for LookAt. — [IKControl](https://create.roblox.com/docs/reference/engine/classes/IKControl)
- `Pole` defaults to `nil`. With no pole, "the solver will try to make elbows and knees bend appropriately". The limb is "Arm" for LeftHand/RightHand with the matching UpperArm, and "Leg" for LeftFoot/RightFoot with the matching UpperLeg. "In all other cases, if you don't specify a pole, the chain might not bend as you expect." — [IKControl](https://create.roblox.com/docs/reference/engine/classes/IKControl)
- `Priority` (int, default 0): "higher-priority controls are resolved later because their result might override the previous result of other controls". — [IKControl](https://create.roblox.com/docs/reference/engine/classes/IKControl)
- `SmoothTime` (default 0.05): "The behavior is that of a critically-damped spring… A value of 0 disables smoothing". `GetRawFinalTarget()` and `GetSmoothedFinalTarget()` return the target before and after smoothing. — [IKControl](https://create.roblox.com/docs/reference/engine/classes/IKControl)
- `Weight` (0–1, default 1) is "truncated" outside that range, and "Weight at 0 doesn't disable the control. Set Enabled to false for that". `Enabled` defaults to `true`. — [IKControl (summary)](https://create.roblox.com/docs/reference/engine/classes/IKControl)
- Target tracking: "If you set a Target that will be moved either by physics or a script, at each frame the IKControl will try to satisfy it". — [IKControl](https://create.roblox.com/docs/reference/engine/classes/IKControl)
- Joint limits: `Workspace.IKControlConstraintSupport` "Enables support for constraints for IKControls. The Default value is the same as Enabled. If disabled, IKControls ignore physics constraints." — [Workspace](https://create.roblox.com/docs/reference/engine/classes/Workspace)
- IK guide limits: an elbow `HingeConstraint`, and a wrist `BallSocketConstraint` with `LimitsEnabled` and `UpperAngle = 80` ("approximately how much the wrist should be able to bend"). The constraint's attachments must match the Motor6D parts and the C0/C1 positions, and the constraint and IKControl must share a parent model. "Even with the elbow constraint, the IKControl can still produce unrealistic poses with the wrists." — [Inverse Kinematics guide](https://create.roblox.com/docs/animation/inverse-kinematics)
- AJU: BallSocketConstraint limits apply to IKControls ("A LookAt IKControl no longer twists the neck 180°"). To turn this off, set `LimitsEnabled` to false or disable the constraint. — [[Studio Beta] AJU](https://devforum.roblox.com/t/studio-beta-avatar-joint-upgrade-enabling-physically-simulated-characters/3266099)
- `IKControl` has `memory_category: Animation`. All its properties are "Read Parallel". — [IKControl](https://create.roblox.com/docs/reference/engine/classes/IKControl)
- Community: CCDIKController (dthecoolest), an open-source Motor6D CCD solver, was reported "inaccurate on R6" and "not built to combine with regular animations" except via a `useLastMotor` option. IKB (Inverse Kinematics Bundle) has R6 and R15 arm and leg solvers, with known R6 edge cases. — [CCDIKController](https://devforum.roblox.com/t/ccdikcontroller-alternate-inverse-kinematics-method-for-motor6d-rigs/968275); [IKB](https://devforum.roblox.com/t/ikb-inverse-kinematics-bundle/1909984)

### Inferences
- On R6 every limb is a single part on one joint (Torso→Left Arm), so an IKControl chain is one segment. Only `Rotation`/`LookAt`-style aiming works; there is no elbow or knee. A rider's R6 legs and arms need hand-written single-joint aiming, e.g. a `CFrame.lookAt` from the hip pivot to a stirrup point converted to `Transform`.
- For R15 riders, use one `Position` (or `Transform`) IKControl per leg (ChainRoot = UpperLeg, EndEffector = Foot, Target = stirrup Attachment on the creature) and one per arm (Target = rein Attachment). Set `SmoothTime ≈ 0` when the creature moves fast, or the 0.05 s spring trails the target. The R15 arm and leg chains get automatic pole behaviour; add `Pole` Attachments ahead of the knees to keep them pointing forward on a wide mount.
- IKControl runs in the Animator's evaluation. It is probably subject to the same client-side animation throttling (`PreferLodEnabled`, `EvaluationThrottled`), but that is unverified.

### Gaps
- No official or community per-frame cost for IKControl (per control or per avatar), on any device.
- Replication is not documented: whether an IKControl created on the server under a character solves on each client, and whether its result is visible to others.
- Whether IKControl works on Motor6D chains in R6 beyond the one-segment case is not documented.

## 4. AnimationTracks for comparison: priorities, weights, blending, replication, ownership, the default sit, and Seats

### Takeaway
Tracks blend per joint, from the highest priority down, until the weights for that joint sum to 1. Roblox's default animations play at `Core` (1000, the lowest), so any developer priority overrides them. Animations started by a client on its own character's Animator replicate to everyone; other rigs must be animated from the server, or with a client-created Animator, which then stays local. An animation plays only in experiences of its owner or experiences granted permission (sharing arrived August 2025). Seats weld the HumanoidRootPart "2 studs above the seat" with a `SeatWeld`, and the Animate script then plays `SitAnim` (R15 id 2506281703, per the community).

### Cited Findings
- Priority evaluation: "the tracks are evaluated in order from high to low priority, per joint, while the total track weight sum remains less than 1.0. When the track weight sum reaches or exceeds 1.0 for a joint, evaluation stops and no lower-priority tracks will be evaluated for that joint. AnimationTracks with the same priority that are playing concurrently will blend proportional to their track weights (normalized if the sum exceeds 1)." — [AnimationPriority](https://create.roblox.com/docs/reference/engine/enums/AnimationPriority)
- Enum values: `Idle` = 0, `Movement` = 1, `Action` = 2, `Action2` = 3, `Action3` = 4, `Action4` = 5 ("the highest priority"), `Core` = 1000. "Roblox's default character animations, including catalog animation bundles, play at Core priority. Idle through Action4 priority are for developer use." — [AnimationPriority](https://create.roblox.com/docs/reference/engine/enums/AnimationPriority)
- `Play(fadeTime = 0.1, weight = 1, speed = 1)`, `Stop(fadeTime = 0.1)`, `AdjustWeight(weight = 1, fadeTime = 0.1)`, `AdjustSpeed(speed = 1)`. "A positive value for speed plays the animation forward, a negative one plays it backwards, and 0 pauses it."
  - Weight "moves from WeightCurrent to WeightTarget". The two "should not be checked for equality with the == operator".
  - "After calling Stop(), subsequent calls to Stop() and AdjustWeight() will not work as expected."
  - A fadeTime of 0 on Motor6Ds with `MaxVelocity` 0 can freeze joints.
  - Tagged "Not Replicated": `IsPlaying`, `Length`, `Speed`, `TimePosition`, `WeightCurrent`, `WeightTarget`. — [AnimationTrack](https://create.roblox.com/docs/reference/engine/classes/AnimationTrack)
- `Animator:LoadAnimation()` "always creates a new AnimationTrack instance which may impact game performance if overused". Use `GetTrackByAnimationId()` to find an existing track. "the Animator must be in the Workspace before making a call to LoadAnimation()". — [Animator](https://create.roblox.com/docs/reference/engine/classes/Animator)
- Replication: "If an Animator is a descendant of a Humanoid or AnimationController in a player's Player.Character, animations started on that player's client will be replicated to the server and other clients. If the Animator is not a descendant of a player character, its animations must be loaded and started on the server to replicate. The Animator object must be initially created on the server and replicated to clients for animation replication to work at all. If an Animator is created locally, then AnimationTracks loaded with that Animator will not replicate." — [Animator](https://create.roblox.com/docs/reference/engine/classes/Animator)
- Ownership and permissions. Restricted assets "can only be used after the asset owner grants permission". "If a creator or game doesn't have permission to use an asset, it cannot load in Studio, and a clickable error message displays", and at runtime "the asset is not visible or audible". "Using your own assets in your own published games — your assets are always accessible to you in your own games." Animations sit under Creator Dashboard > Development Items > Animations > Permissions, which has Collaborators and Experiences tabs (universe IDs). "Game grants are permanent." "Animations… have their own creation defaults and are not changed by the Asset Privacy setting." — [Asset privacy](https://create.roblox.com/docs/projects/assets/privacy)
- Sharing animations with connections, groups and experiences was announced 2025-08-21. "We also hear you on needing a way to share animations more publicly and are looking into how to solve this", so there are no public animations. — [Sharing Animation Assets with Connections and Groups](https://devforum.roblox.com/t/sharing-animation-assets-with-connections-and-groups/3892540)
- Default Animate script channels: `run.RunAnim`, `walk.WalkAnim`, `jump.JumpAnim`, `idle.Animation1/2`, `fall.FallAnim`, `swim.Swim`, `swimidle.SwimIdle`, `climb.ClimbAnim`. The docs table omits sit. Catalog ids are listed per pack, e.g. Ninja run `656118852`. — [Use animations](https://create.roblox.com/docs/animation/using)
- Default R15 sit (community): Roblox "changed their "sit" animation from rbxassetid://507768133 to rbxassetid://2506281703" around October 2018. Old packs still carry the old id, which makes avatars sit too low. — [Solution for players sitting really low in seats (2019-01-18)](https://devforum.roblox.com/t/solution-for-players-sitting-really-low-in-seats-other-animation-problems-resulting-from-presumably-rthro-scaling/226856)
- Seats: "a Weld is created between the seat and the part. The C0 and C1 properties are configured so that the character is welded 2 studs above the seat. This weld is named 'SeatWeld' and parented to the seat." `Seat.Occupant` becomes the Humanoid and `Humanoid.SeatPart` the seat. `Seat:Sit(humanoid)` forces a sit. Jumping, or destroying the SeatWeld, exits. There is a 3 s per-character, per-seat cooldown that "may change and should not be relied upon". — [Seat](https://create.roblox.com/docs/reference/engine/classes/Seat)
- `Humanoid.Sit`: "If the Humanoid isn't attached to a seat while in its sitting state, it will trip over with no collision in its legs." — [Humanoid](https://create.roblox.com/docs/reference/engine/classes/Humanoid)
- `VehicleSeat` "forwards the movement inputs to any connected motor joints". Its properties are `Throttle`, `Steer`, `ThrottleFloat`, `SteerFloat`, `MaxSpeed`, `Torque`, `TurnSpeed`, `HeadsUpDisplay`, `Disabled` and `Occupant`. "Movement control will only detect motors connected directly to the vehicle seat, or through another rigid connection." — [VehicleSeat](https://create.roblox.com/docs/reference/engine/classes/VehicleSeat)
- Since 2025-12-12, "Seating (or in general Weld/Constraint) changes will not cause FastCluster rebuilds". Developers should still "Avoid adding or removing geometry-bearing parts under an avatar Model when changing seats". — [Making Avatar Rendering More Performant](https://devforum.roblox.com/t/making-avatar-rendering-more-performant/4147160)

### Inferences
- A rider pose can be built as follows:
  1. Weld the HumanoidRootPart to a creature attachment, either with a `Seat` or with our own Weld or RigidConstraint *outside the avatar model*.
  2. Set `Humanoid.Sit = true`, or play our own riding track at `Action` priority, which overrides the Core sit and idle tracks.
  3. Each frame in PreSimulation, multiply procedural lean, bounce and IK-like offsets into `Transform`.

  The seat's fixed "2 studs above" offset does not scale with the body, so tall Rthro or small avatars sit at the wrong height. Compute the weld offset from the measured rig instead (section 1).
- Tracks played from the rider's own client on its own character replicate. That suits coarse poses such as mount, dismount and a base sit. The fine, continuous lean must be computed on every client.
- An animation we upload under the developer's account plays in the developer's own experiences (Test1 is the developer's), but not in experiences of other owners without a grant. Roblox's default and catalog animations evidently play everywhere, since every experience's default characters use them, but no page states the rule.

### Gaps
- The default R6 sit animation id, and an official source for the R15 sit id, were not found.
- What exactly happens at runtime to an animation without permission (silent no-op versus a load error event) is not documented beyond "not visible" and an Output error.
- Whether Roblox-owned animations are explicitly "Open Use" is not documented.

## 5. Loading avatars: HumanoidDescription APIs, client vs server, rate limits, R6/R15 choice, and client-only avatars

### Takeaway
As of 2026 the API names are the `…Async` variants: `Players:GetHumanoidDescriptionFromUserIdAsync`, `CreateHumanoidModelFromDescriptionAsync`, `CreateHumanoidModelFromUserIdAsync` and `Humanoid:ApplyDescriptionAsync/ApplyDescriptionResetAsync`. The non-Async ones are deprecated. The docs don't state client or server limits, but the community consistently reports that `ApplyDescription` and `CreateHumanoidModelFromDescription` error on the client ("can only be called by the backend server"). Since 2025-10-27 server-side asset-type verification defaults to `Always`. A player's preferred rig comes from `GetCharacterAppearanceInfoAsync(userId).playerAvatarType` ("R15" or "R6"). The experience setting is Avatar Settings' R6 / R15 / "R15 & R6"; the last presumably corresponds to `GameAvatarType.PlayerChoice`. Client-only avatars are built on the server, shipped to clients, and cloned locally.

### Cited Findings
- The deprecated `CreateHumanoidModelFromDescription`, `CreateHumanoidModelFromUserId`, `GetHumanoidDescriptionFromOutfitId` and `GetHumanoidDescriptionFromUserId` are "Superseded by …Async(), which should be used in new work". `GetCharacterAppearanceAsync` "is deprecated. Do not use it for new work." No deprecation date is given. — [Players](https://create.roblox.com/docs/reference/engine/classes/Players)
- `GetHumanoidDescriptionFromUserIdAsync(userId)` "Returns a HumanoidDescription which specifies everything equipped for the avatar of the user… Also includes scales and body colors." It yields. Security: None. — [Players](https://create.roblox.com/docs/reference/engine/classes/Players)
- `CreateHumanoidModelFromDescriptionAsync(description, rigType, assetTypeVerification = Default)` "Returns a character Model equipped with everything specified in the passed in HumanoidDescription, and is R6 or R15 as specified by rigType". It yields. — [Players](https://create.roblox.com/docs/reference/engine/classes/Players)
- `GetCharacterAppearanceInfoAsync(userId)` returns a dictionary with `playerAvatarType` ("Either "R15" or "R6""), `scales` (bodyType, head, height, proportion, depth, width), `bodyColors`, and `assets` (id, name, assetType), and "does not load assets". — [Players](https://create.roblox.com/docs/reference/engine/classes/Players)
- `ApplyDescriptionAsync`: "A copy of the passed HumanoidDescription is cached as the HumanoidDescription for the Humanoid. This method is optimized through making the assumption that only this method is used to change the appearance… If you want to use this method in conjunction with other means of updating the character, Humanoid:ApplyDescriptionResetAsync() will always ensure the character reflects the passed in HumanoidDescription." — [Humanoid](https://create.roblox.com/docs/reference/engine/classes/Humanoid)
- `AssetTypeVerification`:
  - `Default` = 1.
  - `ClientOnly` = 2: "Only verify asset types on the client. Asset type verification can not be turned off on the client."
  - `Always` = 3: "Always verify the asset types to be loaded and disallow loading models".
  - "You should set this to Always unless you want to load non-catalog assets." — [AssetTypeVerification](https://create.roblox.com/docs/reference/engine/enums/AssetTypeVerification)
- The Avatar Team changed the default from `ClientOnly` to `Always` ("any assets loaded onto a humanoid are verified by the server"), effective "Monday, October 27, 2025". A community reply in that thread: "Inserting models by calling ApplyDescription on the client was never supported." — [[Potential Action Required] Update for HumanoidDescription APIs (2025-10-07)](https://devforum.roblox.com/t/potential-action-required-update-for-humanoiddescription-apis/3982903)
- Client calls fail, per the community: "the error 'Humanoid:ApplyDescription() can only be called by the backend server'". One community reply says ApplyDescription and GetHumanoidDescriptionFromUserId are server-only, and that GetCharacterAppearanceInfoAsync works on the client (from search summaries). In April 2025 a developer built client-only rigs by applying on the server; how was not shared. — [Allow HumanoidDescriptions to be used on the client](https://devforum.roblox.com/t/allow-humanoiddescriptions-to-be-used-on-the-client/375072); [Unable to use Humanoid:ApplyDescription() … on the client](https://devforum.roblox.com/t/unable-to-use-humanoidapplydescription-to-create-a-rig-entirely-on-the-client/3620600)
- `HumanoidDescription.UseAvatarSettings`: "When true, Humanoid:ApplyDescriptionAsync or Players:CreateHumanoidModelFromDescriptionAsync will also apply the Avatar Settings set for the universe to the model." `StaticFacialAnimation = true` makes a dynamic head show "a static mood pose without any animated facial movement". — [HumanoidDescription](https://create.roblox.com/docs/reference/engine/classes/HumanoidDescription)
- HumanoidDescription properties:
  - Body parts: `Head`, `Torso`, `LeftArm`, `RightArm`, `LeftLeg`, `RightLeg`.
  - Clothing: `Shirt`, `Pants`, `GraphicTShirt`, `Face`.
  - Colours: `HeadColor` … `RightLegColor`.
  - Accessories: `HatAccessory`, `HairAccessory`, `FaceAccessory`, `NeckAccessory`, `ShouldersAccessory`, `FrontAccessory`, `BackAccessory`, `WaistAccessory`, and `GetAccessories(includeRigidAccessories)`/`SetAccessories(list, includeRigidAccessories)` with `Order`, `AssetId`, `Puffiness`, `AccessoryType`, `IsLayered`.
  - Animations: `ClimbAnimation`, `FallAnimation`, `IdleAnimation`, `JumpAnimation`, `MoodAnimation`, `RunAnimation`, `SwimAnimation`, `WalkAnimation`. — [HumanoidDescription](https://create.roblox.com/docs/reference/engine/classes/HumanoidDescription)
- `GameAvatarType`: `R6` = 0, `R15` = 1, `PlayerChoice` = 2. With PlayerChoice the rig is "determined by a player's character settings set on the website in the 'Edit Avatar' page". — [GameAvatarType](https://create.roblox.com/docs/reference/engine/enums/GameAvatarType)
- Avatar Settings (Studio File menu or Avatar tab): "Sets the default avatar type to either R6, R15, or R15 & R6". Its warning: Avatar Settings "modifies underlying game defaults that are not visible outside of the settings interface or accessible with scripts". The **Animation Packs** setting chooses Player Choice, Standard R15 or Standard R6. — [Avatar Settings](https://create.roblox.com/docs/studio/avatar-settings)
- Spawning with a description: `Player:LoadCharacterWithHumanoidDescriptionAsync()`. `StarterPlayer.LoadCharacterAppearance = false` gives grey characters. `StarterPlayer.LoadCharacterLayeredClothing` and `EnableDynamicHeads` gate layered clothing and dynamic heads. — [StarterPlayer](https://create.roblox.com/docs/reference/engine/classes/StarterPlayer); [Character appearance](https://create.roblox.com/docs/characters/appearance)
- In 2024 the "Upgraded HumanoidDescription API" introduced instance-based body parts and accessories and an `ApplyDescriptionFinished` event (from a search-result summary; I did not open the post). — [Upgraded HumanoidDescription API](https://devforum.roblox.com/t/upgraded-humanoiddescription-api/3105706)

### Inferences
- To show riders as the player's own avatar:
  - **Your own rider** is your spawned character. It is server-built (and on AJU rigs in Phase 2), and your client already owns its physics and animation.
  - **Copies of other players**, such as a fake rider on an NPC creature or a preview, have to be built by the server (`CreateHumanoidModelFromDescriptionAsync` with `Always` verification) and replicated as a template, which every client then clones into a local pool. The people system in this repo already works this way.
  - Placing a template under one player's `PlayerGui` would replicate it to that player only. That is a known trick and untested here, so it is folklore. The clone still has to go into `Workspace` before `LoadAnimation` will work.
- To choose R6 or R15 per player when the experience is set to R15 & R6, read `Humanoid.RigType` on the spawned character. For a user not in the server, read `playerAvatarType` from `GetCharacterAppearanceInfoAsync`.

### Gaps
- No documented rate limits or caching for `GetHumanoidDescriptionFromUserIdAsync`, `CreateHumanoidModelFromDescriptionAsync`, `GetCharacterAppearanceInfoAsync` or `ApplyDescriptionAsync`, and no official client/server table. The client restriction is community-reported.
- Whether `GetHumanoidDescriptionFromUserIdAsync` works in a LocalScript in 2026 could not be confirmed from a primary source.

## 6. Keeping a Humanoid cheap

### Takeaway
Roblox says a Humanoid "comes with a significant computation cost". The documented levers are:
- `EvaluateStateMachine = false`, which stops forces, floor and ladder sensors, collision changes and automatic state transitions, while appearance still works.
- `SetStateEnabled(false)` on unused states.
- No name or health display.
- Never editing the avatar hierarchy after it is built, and attaching other parts outside the avatar model.
- Playing NPC animations on the client.
- Using AnimationController instead of Humanoid where clothing isn't needed.

A Humanoid in a model has one rendering upside: it forces one unified FastCluster, so moving skinned meshes don't rebuild spatial clusters. No per-Humanoid microsecond figures have been published.

### Cited Findings
- `EvaluateStateMachine = false` means:
  - "No forces - The humanoid will not apply forces to any of its parts."
  - "No sensors - The humanoid will not run any spatial queries to detect floors, ladders, or other obstacles (such as auto-jump)."
  - "No collision changes - The humanoid will not alter the collision state of any of the character parts. By default, only the torso and head have Part.CanCollide enabled."
  - "No state transitions or replication - The humanoid will not automatically update its state. You can still set humanoid state with a script, but it will not automatically replicate."
  - It does **not** stop state events (so the Animate script still reacts), appearance ("HumanoidDescription, clothes, accessories and other humanoid rendering behavior"), the camera following `RootPart`, or `MoveDirection` updates. — [Humanoid.EvaluateStateMachine](https://create.roblox.com/docs/reference/engine/classes/Humanoid)
- Performance guide on Humanoids:
  - A Humanoid "comes with a significant computation cost".
  - Common problems: "Leaving all HumanoidStateTypes enabled on NPCs"; "Instantiating, modifying, and respawning models with Humanoids or skinned MeshParts frequently… particularly if these models use layered clothing"; "Using Humanoids in cases where they are not required"; "Playing animations on a large number of NPCs from the server".
  - Fixes: "Play NPC animations on the client… creating the Animator on the client and running the animations locally"; "For static NPCs, use a simple AnimationController"; "Disable unused humanoid states"; "Pool NPC models with frequent respawning"; "Avoid making changes to the avatar hierarchy after it is instantiated"; "If you need to attach any BasePart objects to the avatar, do so outside the hierarchy of the avatar Model."
  - MicroProfiler tags: `stepHumanoid` (Humanoid control and physics), `stepAnimation` (Humanoid and animator animation), `updateInvalidatedFastClusters` (instantiating or modifying an avatar). "lengthy updateInvalidatedFastClusters tags (over 4 ms) are often a signal that avatar instantiation/modification is triggering excessive invalidations." — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- FastClusters: "Skinned MeshParts that are part of a Model without a Humanoid are grouped using spatially-organized FastClusters. When these MeshParts move, they must be continually added to and removed from these spatial clusters… A highly effective workaround is to embed a Humanoid within the Model… mandating the use of a single, unified FastCluster for the entire Model… it may introduce memory overhead." — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- Name and health display: `DisplayDistanceType` is `Viewer`, `Subject` or `None` ("the name and health bar never appear"). `NameDisplayDistance` and `HealthDisplayDistance` set the ranges. — [Humanoid](https://create.roblox.com/docs/reference/engine/classes/Humanoid)
- `RequiresNeck` "defaults to true"; disable it so a character doesn't die when the Neck is removed or disconnected. `BreakJointsOnDeath` "Defaults to true." — [Humanoid](https://create.roblox.com/docs/reference/engine/classes/Humanoid)
- Community anecdote: 250 moving NPCs ran at about 35 FPS with 13 HumanoidStates disabled, against 27 FPS with none. A system with no Humanoids and no server parts held 40 FPS with 400 animated NPCs (search-result summaries; anecdotal, devices unknown). — [Managed about 1500 NPCs](https://devforum.roblox.com/t/any-optimalization-tips-managed-about-1500-npcs-mostly-without-lag/284180/12); [Optimizing hundreds of Moving NPCs Rendering](https://devforum.roblox.com/t/optimizing-hundreds-of-moving-npcs-rendering/3074292)

### Inferences
- For riders that are copies of avatars (not player characters):
  - Keep the Humanoid (clothing needs it) with `EvaluateStateMachine = false`, `DisplayDistanceType = None` and `RequiresNeck = false`.
  - Turn every part's `CanCollide`/`CanTouch`/`CanQuery` off, `Massless = true`, and weld the root to the creature.
  - Remove or disable the Animate script and drive the joints from our own code.

  For the player's own character, `EvaluateStateMachine = false` would also stop its movement physics. Under this project's client-owned movement that may be acceptable while riding, but test how it interacts with the PlayerModule stubs.
- Never parent creature parts (saddle, creature mesh) inside the avatar model. Weld across, from a part outside the model, as the docs advise.

### Gaps
- No published per-frame cost of an idle Humanoid with `EvaluateStateMachine = false`, on server or client, or on phones.
- No figures on the memory cost of a Humanoid over an AnimationController.

## 7. Mobile cost: draw calls, memory, layered clothing, dynamic heads, throttling, and Transform vs BulkMoveTo

### Takeaway
Roblox's own mobile levers for many avatars are:
- **SLIM avatars** (`Workspace.EnableSLIMAvatars`, client beta December 2025, avatars around May 2026). These swap far *R15 player characters* for animated composite stand-ins, cutting a crowd from about 2.6 M to about 170 k triangles in Roblox's example.
- **Client animator throttling** (`Workspace.ClientAnimatorThrottling`, `Animator.PreferLodEnabled`, `EvaluationThrottled`), which lowers the animation update rate for remote models by screen size, FPS and animation count.

NPC copies of avatars, R6, custom-scaled bodies and avatars modified after load are excluded from SLIM, so they are our own LOD problem. Layered clothing's cost is mostly *rebuilds*: equip, respawn, scale changes and some property changes. Writing Transforms is the documented cheap path. BulkMoveTo is for moving many parts and is "fast enough" rarely matters. There is no official "N avatars on a 2 GB phone" figure.

### Cited Findings
**Budgets and draw calls**
- R15 body triangle budgets: DynamicHead 4,000; Torso 1,750; each arm and leg 1,248; total 10,742 tris. Marketplace textures are capped at 2048×2048. — [Character body specifications](https://create.roblox.com/docs/avatar/character-bodies/specifications)
- Draw calls: "the Roblox Engine utilizes a process called instancing to collapse identical meshes with the same texture characteristics into a single draw call". The guide's example baseline device budget is to "stay below 1,000 draw calls and 1,000,000 triangles". — [Improve performance](https://create.roblox.com/docs/performance-optimization/improve); [Design for performance](https://create.roblox.com/docs/performance-optimization/design)
- `Workspace.MeshPartHeadsAndAccessories` (Default = Enabled): "built-in avatars will use MeshParts for the character's head and accessories". — [Workspace](https://create.roblox.com/docs/reference/engine/classes/Workspace)

**SLIM**
- SLIM (Scalable Lightweight Interactive Models) renders standard player characters as "lightweight, animated stand-ins that maintain visual fidelity at a fraction of the rendering cost".
  - Supported: R15 avatars with a body, dynamic head, standard or advanced R15 rig, and rigid or layered accessories.
  - Excluded: "R6 avatars", "NPC characters (even R15 standard-rig)", "Avatars with custom proportions, body scaling, or experience-applied avatar settings", and avatar changes after `CharacterAppearanceLoaded`.
  - Requires `StreamingEnabled`, a place saved to Roblox, and Team Create.
  - It uses four distance zones, with numbers not given.
  - Example: far, about 170,000 tris and 4,000 client instances (on) against 2,600,000 tris and 60,000 (off). Near, about 100,000 tris and 31,000 (on) against 670,000 and 60,000 (off).
  - Known issues: "Visual glitches on animated SLIM avatars" from "bone replication timing". The docs advise checking "that animation scripts aren't modifying bone transforms outside of the standard animation pipeline". SLIM animations are throttled "based on scene importance and available bandwidth". — [SLIM](https://create.roblox.com/docs/workspace/streaming/slim)
- `Workspace.EnableSLIMAvatars` is a RolloutState and "cannot be set through developer-facing Luau". — [Workspace](https://create.roblox.com/docs/reference/engine/classes/Workspace)
- Timeline: SLIM was announced in December 2025 (client beta); a May 2026 weekly recap says "SLIM now supports R15 platform avatars" when streamed out (from the search summary). — [Roblox newsroom, Introducing SLIM (Dec 2025)](https://about.roblox.com/it/newsroom/2025/12/introducing-roblox-slim-scalable-lightweight-interactive-models); [[Client Beta] Introducing SLIM](https://devforum.roblox.com/t/client-beta-introducing-scalable-lightweight-interactive-models-slim/4034709); [Weekly Recap: May 11 to May 15, 2026](https://devforum.roblox.com/t/weekly-recap-may-11-to-may-15-2026/4638298)
- Trade press reports Roblox pitching SLIM to run complex avatars on low-end Android (a Q2 2026 earnings-call remark; secondary source). — [mobilegamer.biz](https://mobilegamer.biz/roblox-says-new-slim-tech-will-let-complex-avatars-run-on-low-end-android-as-it-pushes-mobile-first-game-creation/)

**Animation throttling**
- `Workspace.ClientAnimatorThrottling` (`ClientAnimatorThrottlingMode`: Default, Disabled, Enabled): "animations on remotely-simulated Model instances will begin to throttle. The throttler calculates throttling intensity using: Visibility of a Model in relation to the Camera; In-game FPS; Number of active animations". — [Workspace](https://create.roblox.com/docs/reference/engine/classes/Workspace)
- `Animator.PreferLodEnabled` defaults to true: "the engine may reduce animation evaluation frequency for remotely-simulated characters based on distance, screen coverage, and frame budget". Setting it false makes the Animator "always evaluate at full fidelity… However, disabling LOD for many animators simultaneously can impact performance". — [Animator](https://create.roblox.com/docs/reference/engine/classes/Animator)
- History:
  - 2022-02-18: "throttling works on clients only and does not affect network bandwidth"; it "aims to preserve visual quality for characters that occupy a larger share of screen space". A community member estimated small models were throttled to about 2–3 fps. — [Updates to Animation Throttling](https://devforum.roblox.com/t/updates-to-animation-throttling/1672224)
  - 2022-09-01: plan to remove the property so throttling is "enabled automatically for all places". `PreferLodEnabled` was added in October 2022 and is a "hint", "not a guarantee". — [Phasing out Workspace.ClientAnimatorThrottling](https://devforum.roblox.com/t/phasing-out-workspaceclientanimatorthrottling/1968212)
  - A third-party site claims "Phase 3" made throttling permanent and always on from 2026-04-29. That is unverified, and it conflicts with the property still existing in the November 2026 docs. — [creation.dev (unverified)](https://www.creation.dev/learn/roblox-clientanimatorthrottling-phase-3-performance-update-2026)

**Layered clothing**
- `WrapLayer.AutoSkin` defaults to `Disabled`. It decides "whether the engine runs an automatic skinning-transfer pass when layered clothing processes an accessory". "Skinning transfer copies bone weights from the body part the accessory is fitted to so the accessory mesh animates with the character rig." — [WrapLayerAutoSkin](https://create.roblox.com/docs/reference/engine/enums/WrapLayerAutoSkin)
- With Automatic Skinning Transfer, "the Roblox engine creates and applies skinning at runtime". — [Automatic Skinning Transfer](https://create.roblox.com/docs/avatar/automatic-skinning-transfer)
- `Workspace.LayeredClothingCacheOptimizations` "Controls whether the engine caches layered clothing rendering data to improve performance for experiences with many characters wearing layered clothing". — [Workspace](https://create.roblox.com/docs/reference/engine/classes/Workspace)
- 2025-12-12 rendering post:
  - FastCluster builds filter unneeded parts, and seating, tool equip and most highlight changes no longer rebuild.
  - "equipping and unequipping Layered Clothing, death/respawn of an avatar" and avatar scale changes still drop frames.
  - `Part.Color`, `Part.Transparency` and `SurfaceAppearance.Color` changes still rebuild "until the early 2026 update", which would make "Layered Clothing fully asynchronous".
  - Commenters reported about 15% better P90 framerate, and rebuilds of about 2 ms "with my most demanding outfits" (R6).
  - "Tools should have rigid parts only." — [Making Avatar Rendering More Performant](https://devforum.roblox.com/t/making-avatar-rendering-more-performant/4147160)
- Earlier community reports: layered clothing "causes lag spikes when updating unrelated part properties". The original launch post (around 2021) warned that layered clothing experiences "will generally be more performance intensive" (both from search summaries; threads not opened). — [LC lag spikes thread](https://devforum.roblox.com/t/layered-clothing-causes-lag-spikes-when-updating-unrelated-part-properties/2218489); [3D Layered Clothing is now available](https://devforum.roblox.com/t/3d-layered-clothing-is-now-available/1517745)

**Transform vs BulkMoveTo**
- `WorldRoot:BulkMoveTo(partList, cframeList, eventMode = FireAllEvents)` is "a very fast way to move large numbers of parts". `Enum.BulkMoveMode.FireCFrameChanged` "reduces per-part event overhead". "Note that you should only use this function if you're sure that part movement is a bottleneck… Simply setting the CFrame property of individual parts and welded models is fast enough in the majority of cases." — [WorldRoot](https://create.roblox.com/docs/reference/engine/classes/WorldRoot); [BulkMoveMode](https://create.roblox.com/docs/reference/engine/enums/BulkMoveMode)
- Transform writes are applied "as a batch in a parallel job", which "is much more efficient than many immediate updates". — [Motor6D](https://create.roblox.com/docs/reference/engine/classes/Motor6D)
- Community anecdotes, from search summaries without controlled tests: one developer found BulkMoveTo slower than writing Motor6D transforms; another reports about 6 ms dropping to about 1 ms after moving about 1,000 assemblies through Motor6Ds; another found the parallel transform job a bigger bottleneck than BulkMoveTo. There is no bulk API for Transforms, only feature requests. — [Struggling to efficiently move 1000 assemblies](https://devforum.roblox.com/t/struggling-to-efficiently-move-1000-assemblies/4203225); [BulkMoveTo for Transform properties](https://devforum.roblox.com/t/bulkmoveto-for-transform-properties/1337793); [BulkTransformTo / Broadened BulkMoveTo](https://devforum.roblox.com/t/bulktransformto-broadened-bulkmoveto/3602053)

### Inferences
- Approximate cost of one avatar as drawn: up to about 10.7 k body tris (often far fewer for blocky bodies), plus a head of up to 4 k tris for dynamic heads, plus accessories (each a separate MeshPart and texture, so at least one draw call each unless identical across avatars). Different avatars rarely share meshes, so instancing rarely helps across riders. A 10–20 player server with every player riding is about 20 avatars with all their accessories. That is within the guide's example budget of 1,000 draw calls only if the rest of the scene is lean. This is an estimate; measure on a phone.
- Writing about 15 joint Transforms per avatar per frame is Roblox's recommended cheap path, applied in one parallel batch. Twenty riders is about 300 writes per frame. On an iPhone, the Luau that *computes* the poses (CFrame maths, interpreted with no `--!native`) probably costs more than the writes. Keep per-joint maths small and run far riders at a lower rate. The rate can follow `Animator.EvaluationThrottled`, or our own distance tiers: full rate near, 15–30 Hz mid, frozen beyond a radius or off-screen.
- BulkMoveTo would mean breaking the joints, anchoring every limb, and computing all part CFrames ourselves. Changing joints and hierarchy on an avatar is exactly what the docs warn triggers FastCluster invalidation. It may also interfere with how skinned avatar bodies deform across part boundaries (unverified). So Transform writes look like the better fit for avatars. This is inference; the docs don't compare the two for rigs.
- SLIM will not help with copies of avatars built from descriptions (NPC copies are excluded). For player characters it may conflict with procedural bone or joint writes ("bone transforms outside of the standard animation pipeline"). Test procedural riders with SLIM on before enabling it.
- Avoid property churn on avatars wearing layered clothing: no per-frame `Transparency` fades or colour tints on avatar parts. Before the early-2026 async update these trigger cluster or clothing rebuilds.

### Gaps
- No official or community measurement of how many animated R15 avatars a 2–3 GB phone sustains, nor the per-avatar memory in MB for body, accessories, layered clothing and dynamic head.
- No measured cost of layered clothing per frame after fitting, as opposed to on equip. The docs imply the fit and skin transfer run when clothing is processed, after which the clothing animates as a skinned mesh, but no numbers exist.
- Whether the "early 2026" asynchronous layered clothing update shipped was not confirmed.
- The docs describe throttling as the Animator skipping evaluation and reusing the last pose (`EvaluationThrottled`), for "remotely-simulated" models only. That implies the local player's own character is not throttled, but nothing states it outright. Whether script writes in PreSimulation are affected in any way is also not documented.

## 8. Community practice: procedural animation modules and how mount games pose riders

### Takeaway
Community practice for procedural character motion is older than the AJU and Transform guidance:
- lean and tilt on the Waist and Root joints;
- springs and lerps toward target angles;
- CCD or FABRIK IK modules (CCDIKController, IKB, the discontinued R15 IKPF).

Many tutorials still write `C0`, which Roblox now advises against and which errors or no-ops on AJU rigs. For mounts the forum advice is a VehicleSeat or Seat on the mount, a weld or WeldConstraint from rider to mount plus a riding animation, or (2018) building the mount inside the character model with a Motor6D to the HumanoidRootPart. I found no first-party description of how Adopt Me, Dragon Adventures or horse games pose riders.

### Cited Findings
- The "Procedural Animation: What it is and how to do it" tutorial describes driving poses with CFrames and notes that "by using the C0 of a motor6D, regular animations can play at the same time as procedural ones" (search summary). — [Procedural Animation: What it is and how to do it](https://devforum.roblox.com/t/procedural-animation-what-it-is-and-how-to-do-it/564782)
- Lean and tilt on R15 is done "by bending the motor6D between upper and lower torso" (Waist), or by applying a move-direction angle to the Root joint. Both come from search-result summaries; the lean threads were not opened, so which thread says what is uncertain. The R6-to-R15 thread says "R15 doesn't have Motor6Ds at the hips on the torso part like R6 does", so R6 tilt scripts turn an R15 character instead of tilting it. — candidates: [Making the torso lean to the humanoids move direction](https://devforum.roblox.com/t/making-the-torso-lean-to-the-humanoids-move-direction/991536), [Running Animation Tilting/Lean](https://devforum.roblox.com/t/running-animation-tiltinglean/1876447); [How to replicate player movement tilt script from R6 to R15](https://devforum.roblox.com/t/how-to-replicate-player-movement-tilt-script-from-r6-to-r15/1471007)
- IK modules:
  - CCDIKController: Motor6D-based CCD; inaccurate on R6; not for blending with animations.
  - IKB: R6 and R15 arm and leg solvers.
  - R15 IKPF: FABRIK foot planting, discontinued. — [CCDIKController](https://devforum.roblox.com/t/ccdikcontroller-alternate-inverse-kinematics-method-for-motor6d-rigs/968275); [IKB](https://devforum.roblox.com/t/ikb-inverse-kinematics-bundle/1909984); [R15 IKPF](https://devforum.roblox.com/t/discontinued-free-r15-ikpf-system-inverse-kinematics-procedural-footplanting/706574)
- Mount threads:
  - 2018: use a VehicleSeat on the horse, moved with BodyVelocity and BodyAngularVelocity. Or make "each mount … a model inside the character with it's torso connected to your humanoidrootpart with a Motor6D joint", so rider and mount animate together.
  - 2026 reply: build a stable bike, hide it, and weld an animated horse to it. — [How To Make A Rideable Mount, Such As Riding A Horse](https://devforum.roblox.com/t/how-to-make-a-rideable-mount-such-as-riding-a-horse/192015)
- Mount locking: add an attachment on the player, WeldConstraint the pet when it is close, and play a mount animation. This comes from a search-result summary; the threads were not opened, so which one says it is uncertain. — candidates: [How to make a rideable pet?](https://devforum.roblox.com/t/how-to-make-a-rideable-pet/1377083), [How do I make a ridable mount? (mech robot creature)](https://devforum.roblox.com/t/how-do-i-make-a-ridable-mount-mech-robot-creature/2034476)
- Mount replication: a welded pet's animation played only for its owner. Replies blamed playing the animation while the mount was still loading on other clients, or suggested Motor6Ds instead of welds (search summary). — [Pet / Rig animations not replicating to other clients](https://devforum.roblox.com/t/pet-rig-animations-not-replicating-to-other-clients-even-if-loaded-by-server-or-all-clients/1321108)
- Roblox's official replacement for C0-based procedural code is to multiply into `Transform` in `PreSimulation`, and to skip when `EvaluationThrottled` is true. — [AnimationConstraint](https://create.roblox.com/docs/reference/engine/classes/AnimationConstraint)

### Inferences
- The "mount inside the character model" pattern contradicts current Roblox guidance. Adding parts under the avatar model triggers FastCluster invalidation, and Roblox says to attach BaseParts outside the avatar hierarchy. Prefer a weld from the rider's HumanoidRootPart to an attachment on a separate creature model.
- Spring-damped lean (critically damped, like IKControl's SmoothTime) applied to the Root, Waist and Neck Transforms is the community-standard look. It is cheap: three joints.

### Gaps
- No primary or developer-authored source on how Adopt Me (ride potions), Dragon Adventures or popular horse games attach and pose riders: weld type, animation versus procedural, replication. Their implementations are closed-source, and I found no talks or posts by their developers.
- I did not verify current, maintained spring modules (e.g. "spr") or their licences in this pass.

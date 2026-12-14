# Phone makers' design systems: published rules for responsive, physical, satisfying touch UI (Apple, Google, Samsung)

Research date 2026-11-12. Apple values come from Apple's developer documentation (HIG pages read through their JSON data, SwiftUI and UIKit API pages) and WWDC session transcripts. Google values come from Google's own code (Jetpack Compose Material 3, Material Components for Android, AOSP) and developer.android.com, because m3.material.io and m2.material.io are client-rendered and the fetch tool got no text from them. Samsung values come from developer.samsung.com/one-ui. Source prose is paraphrased; API signatures and constants are given as published. Findings that rest only on a search-result summary, a press report or a community measurement say so.

## 1. Apple: what do "Designing Fluid Interfaces" (WWDC 2018), "Animate with springs" and "Explore SwiftUI animation" (WWDC 2023) say, and what are SwiftUI's spring values?

### Takeaway
Apple's model is: respond the moment a finger lands, follow it 1:1, keep every motion interruptible and redirectable with its velocity carried into the next motion, and describe motion as springs with two numbers (response or perceptual duration, plus damping or bounce) instead of fixed durations. Start critically damped. Add overshoot only when the gesture driving the motion had momentum or the UI is meant to feel playful, and keep bounce at or under about 0.3; Apple says around 0.4 starts to look exaggerated. Since iOS 17 (2023) a bare `withAnimation` is a smooth spring. The three presets all default to a 0.5 s perceptual duration, with bounce 0 (smooth), 0.15 (snappy) and 0.3 (bouncy).

### Cited Findings

#### WWDC 2018 session 803, "Designing Fluid Interfaces" (2018 guidance; Apple's current HIG Feedback page still lists it as a resource: [HIG Feedback](https://developer.apple.com/design/human-interface-guidelines/feedback))
- **Latency.** The speakers say "Everything needs to respond instantly." Any lag makes an interface's feel drop off sharply, so designers should hunt down timers and delays that creep into taps, presses and every other interaction — [WWDC18 803](https://developer.apple.com/videos/play/wwdc2018/803/)
- **Touch-down vs touch-up.** A button should highlight immediately on touch-down but not confirm the tap until touch-up. Give the tap area an extra margin so taps aren't cancelled by accident. Dragging off and lifting cancels, and dragging back in re-highlights and lets the tap confirm — [WWDC18 803](https://developer.apple.com/videos/play/wwdc2018/803/)
- **Interruption.** Constant redirection and interruption is called out as a major principle. Gestures should be fully redirectable so that thinking and doing happen in parallel, for example swiping home and then on into the next page, or interrupting an app launch to go to multitasking — [WWDC18 803](https://developer.apple.com/videos/play/wwdc2018/803/)
- **No timers for intent.** A finger's pause is detected from the spike in its acceleration rather than a timer, so the faster someone stops, the sooner it's detected — [WWDC18 803](https://developer.apple.com/videos/play/wwdc2018/803/)
- **Spatial consistency ("leave the way you came").** Anything that leaves view and comes back should follow a symmetric path with a consistent off-screen route. iOS navigation slides in from the right and leaves to the right — [WWDC18 803](https://developer.apple.com/videos/play/wwdc2018/803/)
- **Hinting.** A transition should grow from the start state toward the end state, whether a gesture or an animation drives it. Control Center modules grow up and out toward the finger — [WWDC18 803](https://developer.apple.com/videos/play/wwdc2018/803/)
- **Amplification.** Turn a small input into a large output. Build an inertial profile from position, velocity, speed and force, the way scrolling keeps all of the finger's energy and momentum — [WWDC18 803](https://developer.apple.com/videos/play/wwdc2018/803/)
- **Rubber-banding.** At an edge the interface should softly signal that nothing more is there while still tracking the finger. Without it people can't tell a frozen phone from one that has reached the edge. Hand-offs, such as dock to app, should be smooth curves rather than an abrupt moment — [WWDC18 803](https://developer.apple.com/videos/play/wwdc2018/803/)
- **Frames.** Frame rate isn't the whole story; what's in each frame matters. At speed, 30 fps strobes, and 60 fps lets things move a little faster before they strobe. Apple uses motion blur and motion stretching, such as app icons stretching as they open and close — [WWDC18 803](https://developer.apple.com/videos/play/wwdc2018/803/)
- **Behaviour over animation.** Motion should be a conversation between the person and the object, not something the interface prescribes. Objects get different conceptual mass: photos are lighter, apps heavier — [WWDC18 803](https://developer.apple.com/videos/play/wwdc2018/803/)
- **Springs as two design numbers.** Mass, stiffness and damping are hidden behind two properties. *Damping* runs from 100% (no overshoot) to 0% (endless oscillation). *Response* sets how quickly the value tries to reach its target. Springs are deliberately not specified by duration, which reinforces the idea of constant dynamic change — [WWDC18 803](https://developer.apple.com/videos/play/wwdc2018/803/)
- **Starting point.** Apple recommends starting at 100% damping (no overshoot) when tuning elastic behaviour — [WWDC18 803](https://developer.apple.com/videos/play/wwdc2018/803/)
- **When to bounce.** If the gesture driving the motion has momentum, reward it with a little overshoot. In Music, tapping to open Now Playing uses 100% damping (no momentum), and swiping it closed uses 80% — [WWDC18 803](https://developer.apple.com/videos/play/wwdc2018/803/)
- **Functional bounce.** The cover sheet's Flashlight button bounces when tapped, hinting that a firmer press turns it on. Bounce should be purposeful and balanced with utility — [WWDC18 803](https://developer.apple.com/videos/play/wwdc2018/803/)
- **Character.** Combining motion with sound and haptics changes how an interface feels. Behaviours should be treated as a family; for example, scrolling and scroll-to-top move with the same character — [WWDC18 803](https://developer.apple.com/videos/play/wwdc2018/803/)
- **Velocity hand-off / projection.** Picking the nearest end point by position ignores momentum: the picture-in-picture window had to be dragged past halfway, and flicks snapped back. Instead, project where momentum would carry the object using the same deceleration as scrolling (`UIScrollView.DecelerationRate`), then retarget the spring there. The same works for scale and rotation — [WWDC18 803](https://developer.apple.com/videos/play/wwdc2018/803/)
- **Gesture mechanics.**
  - A swipe begins once the touch has moved a set distance, usually 10 points on iOS, and its direction is decided at that moment.
  - Tracking is 1:1 and keeps the point where the finger grabbed; never snap the object's centre to the finger.
  - Velocity comes from the touch history, not just the last position.
  - Avoid recognizers that only report at the end, such as `UISwipeGestureRecognizer`.
  - Recognize every candidate gesture from the start, then cancel the others once intent is clear.
  - Supporting double-tap forces single taps to wait about half a second.

  Source: [WWDC18 803](https://developer.apple.com/videos/play/wwdc2018/803/)
- **Teaching.** Use visual cues such as clipped content, page dots, grabbers and raised switch knobs. Use explanations sparingly. Prototype interactively rather than relying on static mockups — [WWDC18 803](https://developer.apple.com/videos/play/wwdc2018/803/)

#### WWDC 2023 "Animate with springs" (session 10158)
- **Why not linear or ease curves.**
  - Linear motion jumps in velocity at its start and end.
  - An ease-in-out curve can't take an initial velocity, so motion jerks to a halt when the gesture ends.
  - A spring accepts any initial velocity and continues from where the gesture left off.
  - SwiftUI now tracks gesture velocities automatically.

  Source: [WWDC23 10158](https://developer.apple.com/videos/play/wwdc2023/10158/)
- **Continuity.** Springs are presented as the only animation type that stays continuous both from rest and from an initial velocity. When retargeted, a spring uses its current velocity as the initial velocity toward the new target, which makes interruptions feel smooth — [WWDC23 10158](https://developer.apple.com/videos/play/wwdc2023/10158/)
- **The two parameters.** Springs take a *perceptual duration*, which stays put as other parameters change, and a *bounce* from −1 to 1:
  - Positive bounce is underdamped and overshoots.
  - Zero is critically damped, with a long gradual tail.
  - Negative bounce is overdamped, with a flatter tail.

  Source: [WWDC23 10158](https://developer.apple.com/videos/play/wwdc2023/10158/)
- **Tuning.** Choose the duration for pacing first, then the bounce for character:
  - About 0.15 doesn't feel bouncy yet but makes the tail brisker.
  - About 0.3 is noticeably bouncy.
  - Above about 0.4 may look exaggerated on a UI element.
  - Bounce 0 is the default and the most versatile.
  - Add bounce when the UI should feel playful, or physical at the end of a gesture.
  - Keep the character consistent across the app (serious or playful, relaxed or fast-paced).

  Source: [WWDC23 10158](https://developer.apple.com/videos/play/wwdc2023/10158/)
- **Completion timing.** Don't wait for the settling duration before user-facing changes. SwiftUI's completion handler fires on the perceptual duration — [WWDC23 10158](https://developer.apple.com/videos/play/wwdc2023/10158/)
- **Conversion.** With mass = 1, stiffness = (2π ÷ duration)². The talk also gives a damping formula in terms of bounce and duration — [WWDC23 10158](https://developer.apple.com/videos/play/wwdc2023/10158/)
- **One parameter set everywhere.** The same parameters work in SwiftUI `.spring(duration:bounce:)`, UIKit `UIView.animate(duration:bounce:)`, Core Animation `CASpringAnimation(perceptualDuration:bounce:)`, and a `Spring` model that evaluates value and velocity at time *t* — [WWDC23 10158](https://developer.apple.com/videos/play/wwdc2023/10158/)

#### WWDC 2023 "Explore SwiftUI animation" (session 10156)
- **Default animation.** In iOS 17 and aligned releases, a bare `withAnimation` uses a smooth spring — [WWDC23 10156](https://developer.apple.com/videos/play/wwdc2023/10156/)
- **Presets.** SwiftUI has three spring presets, each tunable: smooth (no bounce), snappy (a small bounce) and bouncy (a larger bounce). Apple recommends springs because they preserve velocity and come to rest naturally — [WWDC23 10156](https://developer.apple.com/videos/play/wwdc2023/10156/)
- **Merging.** A new spring merges with a running animation and retargets while preserving velocity. Timing-curve animations instead run together and their results are added — [WWDC23 10156](https://developer.apple.com/videos/play/wwdc2023/10156/)
- **Example.** An avatar scales from 1.0 to 1.5 on tap, while its shadow radius (8 to 12) runs on a separate, more subdued spring — [WWDC23 10156](https://developer.apple.com/videos/play/wwdc2023/10156/)

#### SwiftUI API values (Apple documentation)
- `Animation.spring(response: 0.5, dampingFraction: 0.825, blendDuration: 0)`, available since iOS 13. *Response* is the spring's stiffness expressed as an approximate duration in seconds; 0 means infinitely stiff, for driving interactive animations. *dampingFraction* is a fraction of critical damping. Successive springs on the same property replace each other and preserve velocity — [Apple docs](https://developer.apple.com/documentation/swiftui/animation/spring(response:dampingfraction:blendduration:))
- `Animation.interactiveSpring(response: 0.15, dampingFraction: 0.86, blendDuration: 0.25)`: a lower-response spring meant for interactive animations — [Apple docs](https://developer.apple.com/documentation/swiftui/animation/interactivespring(response:dampingfraction:blendduration:))
- `Animation.spring(duration: 0.5, bounce: 0.0, blendDuration: 0)`. *Duration* is approximately the settling duration, except for very bouncy springs, where it's the oscillation period. *Bounce* 0 is critically damped, up to 1.0 is undamped, and down to −1.0 is overdamped — [Apple docs](https://developer.apple.com/documentation/swiftui/animation/spring(duration:bounce:blendduration:))
- **Preset bases.**
  - `smooth(duration: 0.5, extraBounce: 0.0)` has a base bounce of 0 — [Apple docs](https://developer.apple.com/documentation/swiftui/animation/smooth(duration:extrabounce:))
  - `snappy(duration: 0.5, extraBounce: 0.0)` has a base bounce of 0.15 — [Apple docs](https://developer.apple.com/documentation/swiftui/animation/snappy(duration:extrabounce:))
  - `bouncy(duration: 0.5, extraBounce: 0.0)` has a base bounce of 0.3 — [Apple docs](https://developer.apple.com/documentation/swiftui/animation/bouncy(duration:extrabounce:))
- **Spring conversions.** `Spring(duration: 0.5, bounce: 0.3)` converts to mass 1.0, stiffness 157.9, damping 17.6. `Spring(mass: 1, stiffness: 100, damping: 10)` converts to duration 0.63, bounce 0.5. `Spring` also offers `init(response:dampingRatio:)` and `settlingDuration` — [Apple docs: Spring](https://developer.apple.com/documentation/swiftui/spring)

### Inferences
- **Response and duration are one number.** Apple's iOS 13 *response* and iOS 17 *duration* both equal 2π/√(stiffness/mass), and bounce = 1 − damping ratio when bounce ≥ 0. Apple's two documentation examples check out:
  - 2π/√157.9 = 0.50 s, and 17.6 / (2√157.9) = 0.70, giving bounce 0.3.
  - 2π/√100 = 0.63 s, and 10 / (2 × 10) = 0.5, giving bounce 0.5.

  So the damping formula (mass 1) is damping = 4π(1 − bounce) / duration. The transcript's rendering of it looked garbled.
- **Translated into one vocabulary.**
  - iOS 13–16 default `.spring()`: 0.5 s, bounce 0.175.
  - `.interactiveSpring()`: 0.15 s, bounce 0.14.
  - iOS 17 default and `.smooth`: 0.5 s, bounce 0 (damping ratio 1.0).
  - `.snappy`: damping ratio 0.85. `.bouncy`: damping ratio 0.70.
  - The HUD's window-open spring (response 0.42 s, damping 0.72) is Spring(duration 0.42, bounce 0.28): stiffness ≈ 224, damping ≈ 21.5.
  - The HUD's window-close spring (0.30 s, damping 1.0) is Spring(duration 0.30, bounce 0): stiffness ≈ 439, damping ≈ 41.9.
- **Peak overshoot by damping ratio ζ** (step response, e^(−ζπ/√(1−ζ²))):

  | ζ | Peak overshoot |
  |---|---|
  | 1.0 | 0% |
  | 0.86 | 0.5% |
  | 0.85 | 0.6% |
  | 0.825 | 1.0% |
  | 0.80 | 1.5% |
  | 0.72 | 3.8% |
  | 0.70 | 4.6% |
  | 0.60 | 9.5% |

  The HUD's open spring overshoots its target by about 3.8%, peaking about 0.30 s after it starts.
- **Why a 0.5 s spring doesn't feel slow.** A critically damped spring of duration *d* has covered about 56% of its travel at 0.3*d*, about 82% at 0.5*d* and about 96% at 0.8*d*, because x = 1 − (1 + ωt)e^(−ωt) with ω = 2π/*d*. Most of the movement comes early. The HUD's 0.3 s close is about 82% done after 0.15 s.
- **TweenService vs springs in Roblox.** TweenService plays fixed-duration curves. Starting a new tween mid-flight continues from the current value but not the current velocity, which is exactly the discontinuity WWDC23 describes. A small preallocated Luau spring, integrated per frame or in closed form, keeps velocity across retargets, can be interrupted at any frame, and can take a drag's release velocity as its starting velocity.
- **Apple's damping rule for a HUD.** A window opened by a tap (no momentum) should be critically damped. A window thrown or swiped closed should use about 0.8 damping, with the finger's velocity as its initial velocity.

### Gaps
- **Projection function.** The talk's projection code isn't in the transcript. The version widely reproduced from its slides, `(initialVelocity / 1000) * decelerationRate / (1 - decelerationRate)` with `.normal` ≈ 0.998 and `.fast` ≈ 0.99, couldn't be verified: Apple's `UIScrollView.DecelerationRate` page names the constants without raw values ([Apple docs](https://developer.apple.com/documentation/uikit/uiscrollview/decelerationrate-swift.struct)).
- **Rubber-band formula.** None is published in the sources read. The often-quoted 0.55 constant for UIScrollView is community lore and unverified.
- **System spring values.** Apple doesn't publish the spring values of its own system transitions (sheets, app launch, Control Center) in the sources read.

## 2. Apple: how do iOS buttons and controls respond on touch-down vs touch-up, how far can a finger slide before a press cancels, and how do menus and pickers behave?

### Takeaway
Highlight on touch-down. Act on touch-up while still inside a generous margin; UIKit was measured to tolerate about 70 pt beyond a button's edges, though Apple documents no number. Cancel when the finger leaves that margin, and re-highlight if it comes back. Long press is 0.5 s with 10 pt of allowed drift, and pans start after about 10 pt. Every custom button needs a press state. Menus open next to the finger, quickly and without dimming the screen. They support press, drag and release, and they close on an outside tap. Since iOS 26, menus, sheets, alerts and action sheets grow out of the control that summoned them.

### Cited Findings
- **The touch model.** Highlight immediately on touch-down, confirm on touch-up, add an extra margin around the tap area, cancel by dragging off and lifting, and re-highlight on re-entry — [WWDC18 803](https://developer.apple.com/videos/play/wwdc2018/803/)
- **Press state.** Every custom button should have a press state; without one it can feel unresponsive and leave people unsure their input registered — [HIG Buttons](https://developer.apple.com/design/human-interface-guidelines/buttons)
- **Size and prominence.**
  - A button needs a hit region of at least 44×44 pt (60×60 pt in visionOS).
  - Keep prominent buttons to one or two per view.
  - Use style, not size, to mark the preferred choice.

  Source: [HIG Buttons](https://developer.apple.com/design/human-interface-guidelines/buttons)
- **Slow actions.** For an action that doesn't finish instantly, show an activity indicator inside the button and change its label to say the action is under way (Apple's example turns a checkout label into a checking-out label) — [HIG Buttons](https://developer.apple.com/design/human-interface-guidelines/buttons)
- **Destructive buttons.** A destructive button should never get the primary role, because people sometimes press a prominent button without reading it. Primary buttons use the accent colour; destructive ones use system red — [HIG Buttons](https://developer.apple.com/design/human-interface-guidelines/buttons)
- **Sound.** In visionOS buttons play sounds, because the platform has no haptics — [HIG Buttons](https://developer.apple.com/design/human-interface-guidelines/buttons)
- **Change log.** Buttons was updated for Liquid Glass on 2025-12-16, and button styles and content were updated on 2025-06-09 — [HIG Buttons](https://developer.apple.com/design/human-interface-guidelines/buttons)
- **Control size and spacing (iOS).** The default is 44×44 pt and the minimum 28×28 pt. Leave about 12 pt of padding around elements with a bezel and about 24 pt around the visible edges of elements without one — [HIG Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility)
- **Slide-off distance (undocumented).** Apple publishes no figure. A developer measured UIButton's touch-up area from NSLog output as the bounds expanded by 70 pt on every side — [gist](https://gist.github.com/hatfinch/1552915). Another developer saw `UIControlEventTouchDragExit` fire about 100 px outside the button — [Stack Overflow archive](https://kiwix.lema.org/stackoverflow.com_en_all_2023-11/questions/2723786/uicontroleventtouchdragexit-only-fires-100-pixels-out). See also [Stack Overflow archive](https://kiwix.lema.org/stackoverflow.com_en_all_2023-11/questions/16306884/what-s-up-with-the-size-of-uibutton-s-touch-drag-exit-hit-area). All of these are community measurements.
- **Long press.** `UILongPressGestureRecognizer.minimumPressDuration` defaults to 0.5 s — [Apple docs](https://developer.apple.com/documentation/uikit/uilongpressgesturerecognizer/minimumpressduration). `allowableMovement` defaults to 10 pt — [Apple docs](https://developer.apple.com/documentation/uikit/uilongpressgesturerecognizer/allowablemovement)
- **Pan and double tap.** A swipe starts after about 10 pt of movement, and supporting double-tap makes single taps wait about 0.5 s — [WWDC18 803](https://developer.apple.com/videos/play/wwdc2018/803/)
- **Menus, WWDC 2020 "Design with iOS pickers, menus and actions."**
  - Menus replace action sheets on iPhone and popovers on iPad for non-destructive choices.
  - A menu appears right next to where the person tapped, so the finger travels less.
  - The transition is fast, light and shorter, and doesn't dim the background, unlike the heavy dimmed transition of action sheets.
  - People can press and hold, slide to an item and release, or tap and then tap again.
  - Tapping outside dismisses with no change, so a menu needs no Cancel item.
  - Don't hide primary actions behind a "more" menu.
  - Destructive actions still need confirmation through an action sheet or popover. The confirm control should sit in a different place from the delete control, adding deliberate friction.
  - The compact date picker opens as a modal, and tapping outside it confirms.
  - Menus respect VoiceOver, Increase Contrast, Reduce Motion and Larger Text.

  Source: [WWDC20 10205](https://developer.apple.com/videos/play/wwdc2020/10205/)
- **iOS 26: action sheets.** Action sheets now spring out of the action that triggered them instead of rising from the bottom of the screen — [WWDC25 356](https://developer.apple.com/videos/play/wwdc2025/356/)
- **iOS 26: other presentations.** Menus, alerts, popovers and dialogs flow out of the Liquid Glass controls that present them. Sheets can morph out of their button through a zoom transition — [WWDC25 323](https://developer.apple.com/videos/play/wwdc2025/323/)
- **Touch vs trackpad.** Liquid Glass reacts to direct touch more strongly than to trackpad input (added 2025-09-09) — [HIG Motion](https://developer.apple.com/design/human-interface-guidelines/motion)

### Inferences
- **A UIKit-like press model for the HUD.**
  1. Down: show the press visual immediately.
  2. Move: stay pressed while within a margin outside the bounds.
  3. Leave the margin: release the press visual and do nothing.
  4. Re-enter: press again.
  5. Up while pressed: act.

  iOS's measured tolerance (about 70 pt) is far larger than Android's (bounds plus 8 dp, §7), so iPhone players are used to presses surviving large slides.
- **Avoid double-tap on HUD buttons.** Double-tap on a control that also has a single-tap action costs every single tap about 0.5 s.
- **Menus.** Apple's menu behaviour suits a HUD: anchor the menu at its button, keep the transition short with no dimming, allow press-drag-release selection for practised players, and dismiss on an outside tap.

### Gaps
- **No published press metrics.** Apple publishes no slide-off margin, press-scale amount, or press and release timings for UIKit or SwiftUI buttons in the sources read.
- **Age of the 70 pt figure.** The measurement comes from a gist of about 2012 and may differ on current iOS.

## 3. Apple: haptics (UIFeedbackGenerator, Core Haptics), feedback and sound. Which patterns map to which events, and what does Apple say about overuse?

### Takeaway
Use the system haptic patterns only for their documented meanings, use them consistently, and pair each one with matching visuals and sound. Use them sparingly; Apple's ideal is a haptic people don't consciously notice but would miss if it were gone. Always let players turn them off.
- *Notification* is for outcomes (success, warning, error).
- *Impact* is for physical snaps and collisions, graded by weight (light, medium, heavy) and material (rigid, soft).
- *Selection* is for values changing.

On iPhone, standard switches, sliders and pickers play haptics automatically; ordinary buttons aren't on that list. Feedback should match its significance: show status passively, interrupt only for unexpected irreversible loss, confirm only significant completions, and explain failures.

### Cited Findings
- **Built-in haptics.** On supported iPhones, standard switches, sliders and pickers play haptics automatically — [HIG Playing haptics](https://developer.apple.com/design/human-interface-guidelines/playing-haptics)
- **Best practices.**
  - Use system patterns only for their documented meanings.
  - Be consistent, so people learn cause and effect. A game's mission-failed pattern must not also mark a level complete.
  - Use haptics to complement other feedback, matching their intensity and sharpness to the animation they accompany, optionally synced with sound.
  - Avoid overuse: occasional haptics feel right, frequent ones become tiresome. The best haptic may go unnoticed but would be missed if turned off.
  - In apps, prefer short haptics on discrete events; long-running haptics can suit gameplay.
  - Make haptics optional; the experience must still work without them.
  - Don't disturb the camera, gyroscope or microphone.

  Source: [HIG Playing haptics](https://developer.apple.com/design/human-interface-guidelines/playing-haptics)
- **Custom haptics (Core Haptics).** These are built from *transient* events (brief taps or impulses, like the Flashlight button) and *continuous* events (sustained vibration). Each has *intensity* and *sharpness*: soft, rounded and organic versus crisp, precise and mechanical. Patterns can vary with context; a game character jumping from a tree can hit harder than jumping in place — [HIG Playing haptics](https://developer.apple.com/design/human-interface-guidelines/playing-haptics)
- **iOS feedback generators (`UIFeedbackGenerator`).**
  - *Notification*, for the outcome of a task: Success, Warning, Error.
  - *Impact*, a physical metaphor such as a tap when a view snaps into place or a thud when heavy objects collide: Light, Medium and Heavy (by the size or weight of the colliding UI objects), Rigid (hard or inflexible) and Soft (soft or flexible).
  - *Selection*, while a UI element's value is changing.

  Source: [HIG Playing haptics](https://developer.apple.com/design/human-interface-guidelines/playing-haptics)
- **watchOS vocabulary.** The watch's named haptics are a useful set of meanings: notification, up and down (crossing a threshold), success, failure, retry, start, stop, and click. Overusing click blunts it, and overlapping clicks confuse — [HIG Playing haptics](https://developer.apple.com/design/human-interface-guidelines/playing-haptics)
- **Change log.** The haptics page was last changed on 2024-05-07 (Apple Pencil Pro) and before that on 2023-06-21 (visionOS); nothing was added for iOS 26 — [HIG Playing haptics](https://developer.apple.com/design/human-interface-guidelines/playing-haptics)
- **HIG Feedback.**
  - Feedback reports status, success or failure, warnings, and chances to correct a mistake.
  - Match how feedback is delivered to how significant it is. Status can sit passively where people can check it; a warning about data loss must interrupt.
  - Put status near the thing it describes.
  - Use alerts only for critical, ideally actionable information; frequent use erodes them.
  - Warn only about unexpected, irreversible loss, not loss that is the expected result of an action.
  - Confirm only significant completions. People expect success and mostly need to hear about failure.
  - Explain why a command can't be carried out.
  - Use several channels (colour, text, sound, haptics) so feedback still reaches people who are muted, looking away or using VoiceOver.

  Source: [HIG Feedback](https://developer.apple.com/design/human-interface-guidelines/feedback)
- **Pairing sound, haptics and visuals.** Pair sounds with matching haptics for people who can't hear them, and add visual cues to audio cues, especially for off-screen events in games — [HIG Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility)
- **Motion is never the only channel.** Don't make motion the only way important information is conveyed; supplement it with haptics and audio — [HIG Motion](https://developer.apple.com/design/human-interface-guidelines/motion)
- **Combining channels.** Motion together with sound and haptics changes how an interface feels — [WWDC18 803](https://developer.apple.com/videos/play/wwdc2018/803/)

### Inferences
These apply only where the game can make a phone vibrate.

- **Event mapping for the HUD.**

  | HUD event | Apple pattern | Android constant |
  |---|---|---|
  | Hotbar or tab change, slider step, size-ring tick | Selection | SEGMENT_TICK |
  | A window snapping into place | Impact Light or Soft | — |
  | A big bite or crash | Impact Heavy or Rigid, scaled by shark size | — |
  | Purchase, unlock or evolve | Notification Success | CONFIRM |
  | Can't afford or blocked | Notification Error (Warning when it's only a caution) | REJECT |
- **Buttons don't tick on iOS.** iOS's own UI doesn't play a haptic for ordinary button presses, only for switches, sliders and pickers. A haptic on every HUD button would be louder than the platform itself.
- **Frequency budget.** Eating dozens of fish a minute shouldn't buzz each time. Either reserve haptics for meaningful outcomes, or make the per-eat cue so light it's barely noticed (Android gives the same rule, §9).
- **Match sharpness.** A hard snap gets a crisp click; a soft panel gets a soft, rounded cue.

### Gaps
- **No generator numbers.** Apple publishes no durations or amplitudes for the generator styles, and the HIG gives no numbers for sound design.
- **Not researched.** SwiftUI's `sensoryFeedback` (iOS 17) wasn't covered. Whether Roblox code can drive phone haptics from the GUI was out of scope.

## 4. Apple: what do the HIG pages on Sheets, Alerts and Modality say about presenting and dismissing?

### Takeaway
- Present something modally only when there's a clear benefit, and keep the task short.
- Always provide an obvious way out: on iOS, a toolbar button or a swipe down.
- Confirm before discarding anything the person made.
- Show one modal at a time, and never two alerts.
- Use alerts sparingly: at most three buttons, a title of no more than two lines, nothing at launch, and nothing for undoable actions. The default button goes trailing or top, Cancel leading or bottom.
- Sheets have a medium detent (about half height) and a large one, with a grabber. Swiping down dismisses, and Done is always paired with Cancel.

Since iOS 26, partial-height sheets float inset on glass and become opaque and edge-to-edge at full height.

### Cited Findings
- **HIG Modality.**
  - A modal presents content in a separate mode that blocks the parent view and needs an explicit action to dismiss.
  - Use it only with a clear benefit: critical information, confirming or modifying the last action, a narrow task, or immersion.
  - Keep modal tasks simple, short and streamlined, and don't build an app within the app.
  - Use full-screen modals for in-depth content or complex tasks.
  - Always give an obvious way to dismiss. On iOS people look for a toolbar button or swipe down.
  - Confirm before closing if user-made content would be lost, for example with an action sheet that offers Save.
  - Title the modal after its task.
  - Dismiss one modal before presenting another, and never show more than one alert at a time.
  - Last change: 2023-12-05.

  Source: [HIG Modality](https://developer.apple.com/design/human-interface-guidelines/modality)
- **HIG Sheets.**
  - Sheets are for scoped tasks close to the current context; on iOS and iPadOS they can be nonmodal.
  - Show one sheet at a time; close the first before opening a second.
  - The *large* detent is fully expanded and *medium* is about half height. Medium allows progressive disclosure on iPhone.
  - Give a resizable sheet a grabber; dragging it resizes the sheet, and tapping it cycles detents.
  - People expect to swipe vertically to dismiss rather than tap a button. If swiping would discard unsaved changes, confirm with an action sheet.
  - Cancel or Close discards. Done completes. Always pair Done with Cancel or Back.
  - Don't show Cancel, Done and Back together. Back isn't a dismiss.
  - On iOS, Cancel sits on the leading edge and Done on the trailing edge.
  - Button placement was last changed on 2026-03-24.

  Source: [HIG Sheets](https://developer.apple.com/design/human-interface-guidelines/sheets)
- **iOS 26 sheets.** Partial-height sheets are inset by default with a Liquid Glass background, and at small heights their bottom edges pull in to nest in the display's curved corners. Moving to full height, the background turns opaque and anchors to the screen edges — [WWDC25 323](https://developer.apple.com/videos/play/wwdc2025/323/)
- **Dragging a sheet and modal dimming.** Dragging a sheet up makes its glass recede, grow more opaque and grow slightly in size, signalling deeper engagement. Modal tasks pair Liquid Glass with a dimming layer to focus attention — [WWDC25 356](https://developer.apple.com/videos/play/wwdc2025/356/)
- **HIG Alerts.**
  - Use alerts sparingly. Don't use them for information alone, for common undoable actions (even destructive ones), or when the app starts.
  - The title should describe the situation clearly. Avoid generic "Error" titles and titles that wrap past two lines.
  - Add informative text only if it adds value.
  - An alert has at most three buttons, with one- or two-word titles that describe the result.
  - Use "OK" only in purely informational alerts. Always title a cancel button "Cancel".
  - Put the default button on the trailing side of a row or at the top of a stack, and Cancel on the leading side or bottom. Don't make Cancel the default.
  - Use the destructive style only for destructive actions the person didn't deliberately choose, and include Cancel whenever there's a destructive action.
  - The listed alternative ways to cancel are exiting to the Home Screen and pressing Esc or Command-period on a keyboard; tapping outside isn't listed.
  - On iPhone, prefer an action sheet for choices about an intentional action, and avoid alerts that scroll.
  - Last change: 2024-02-02.

  Source: [HIG Alerts](https://developer.apple.com/design/human-interface-guidelines/alerts)
- **Typography.** In the iOS 26 design, type is bolder and left-aligned at key moments such as alerts and onboarding — [WWDC25 356](https://developer.apple.com/videos/play/wwdc2025/356/)
- **Accessibility.** If a swipe dismisses a view, also provide a button. For time-boxed elements, prefer dismissal by an explicit action over a timer — [HIG Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility)
- **Menus.** Tapping outside a menu dismisses it with no change — [WWDC20 10205](https://developer.apple.com/videos/play/wwdc2020/10205/)

### Inferences
- **HUD windows.**
  - Give each window a close button plus a swipe-down, Back or Esc route.
  - An outside tap closes non-destructive windows (menus, info) but not ones holding unsaved choices or a pending spend.
  - Confirm before discarding.
  - Open one window at a time, with no stacked modals.
  - Keep each task short.
- **Detents on phones.** Apple's two detents suggest a backpack or shop panel with two heights (half and full) and a grabber.

### Gaps
- **Unanswered dismissal questions.** The HIG pages read don't say whether tapping the dimmed area around an iOS sheet dismisses it. Beyond the cancel routes listed for alerts, they don't describe outside-tap behaviour for alerts.

## 5. Apple: what is Liquid Glass (WWDC 2025, iOS 26), how do its controls react to touch, what changed in iOS 27, and what can be imitated without blur or shaders?

### Takeaway
Liquid Glass is Apple's 2025 material for the navigation layer: a glass that bends and concentrates light (lensing) instead of blurring it. Its controls answer touch in several ways:
- They flex like a gel, scale and bounce.
- They light up from inside, with a glow that starts under the fingertip and spreads to nearby glass.
- They can lift up into the glass.
- They morph into whatever they open; menus pop out like a bubble, and sheets and alerts grow out of their button.

Under Reduce Motion the elastic behaviour switches off. iOS 27 (announced 2026-06-08) mainly improved legibility and added a user transparency slider. Roblox can't reproduce the optics, but the *behaviours* (glow from the touch point, gel squash and spring, morph-from-source, adaptive dimming, concentric corners, restraint) are buildable from GuiObjects.

### Cited Findings
- **What it is.** Liquid Glass is a digital material that bends, shapes and concentrates light in real time (lensing), where earlier materials scattered it. Objects materialize in and out by ramping their light bending rather than by fading — [WWDC25 219](https://developer.apple.com/videos/play/wwdc2025/219/)
- **How it reacts to touch.**
  - It flexes instantly and energizes with light.
  - It has a gel-like flexibility that moves with the interaction.
  - It lights from within as feedback: the glow starts under the fingertip and spreads through the element and onto nearby glass elements.
  - Elements can briefly lift up into glass when touched.
  - Glass morphs between controls as the app changes state, and menus pop open like a bubble.
  - When glass flexes or morphs to a larger size, it behaves like a thicker, more substantial material.

  Source: [WWDC25 219](https://developer.apple.com/videos/play/wwdc2025/219/)
- **Interactive glass for custom controls.** On iOS, `.glassEffect(.regular.interactive())` makes custom controls react by scaling, bouncing and shimmering, matching toolbar buttons and sliders. The `.glass` and `.glassProminent` button styles bring this to any button — [WWDC25 323](https://developer.apple.com/videos/play/wwdc2025/323/). `interactive(_:)` gives custom components the same reactions as the system glass button style, reacting to touch and pointer in real time — [Apple docs: Applying Liquid Glass to custom views](https://developer.apple.com/documentation/swiftui/applying-liquid-glass-to-custom-views)
- **Adapting to what's behind it.**
  - Small elements flip between light and dark with the background; large ones don't.
  - Shadows strengthen over text and weaken over light, solid backgrounds.
  - Larger glass gets deeper shadows, stronger lensing and softer scattering.
  - Colourful content nearby spills light onto large surfaces.
  - Unfocused windows recede.

  Source: [WWDC25 219](https://developer.apple.com/videos/play/wwdc2025/219/)
- **Two variants.**
  - *Regular* adapts and works at any size.
  - *Clear* is more transparent and needs a dimming layer. Use it only over media-rich content, where dimming won't hurt and the content on top is bold and bright.
  - Never mix the two. Glyphs on Regular flip light and dark automatically.

  Source: [WWDC25 219](https://developer.apple.com/videos/play/wwdc2025/219/)
- **Tint.** Tint only to emphasize primary elements and actions; when everything is tinted, nothing stands out. Put colour in the content layer instead — [WWDC25 219](https://developer.apple.com/videos/play/wwdc2025/219/)
- **Accessibility settings.**
  - *Reduce Transparency* makes the glass frostier and hides more of what's behind.
  - *Increase Contrast* makes elements mostly black or white with a contrasting border.
  - *Reduce Motion* lowers the intensity of some effects and disables elastic behaviour.
  - All three apply automatically.

  Source: [WWDC25 219](https://developer.apple.com/videos/play/wwdc2025/219/)
- **Where to use it.**
  - Only on the navigation layer floating above content, never in the content layer.
  - No glass on glass.
  - Elements on top of glass use fills, transparency and vibrancy.
  - At rest, keep content from overlapping glass.

  Source: [WWDC25 219](https://developer.apple.com/videos/play/wwdc2025/219/)
- **The wider system ("Get to know the new design system").**
  - Three shape types: fixed radius, capsule (radius = half the height), and concentric (radius = the parent's radius minus the padding).
  - On phones, use capsules with extra margin near the screen edge.
  - Scroll edge effects replace hard dividers with a subtle blur, one per view.
  - Group toolbar items by function and frequency, and don't group symbols with text.
  - The primary action stands apart and is tinted.

  Source: [WWDC25 356](https://developer.apple.com/videos/play/wwdc2025/356/)
- **Floating tab bar.** The iPhone tab bar floats above content and can minimize on scroll, coming back when scrolling reverses — [WWDC25 323](https://developer.apple.com/videos/play/wwdc2025/323/)
- **Morphing.**
  - `GlassEffectContainer` spacing controls how soon nearby glass shapes blend and morph together.
  - `glassEffectID` gives matched-geometry morphs.
  - Use the `materialize` transition for effects farther apart than the container's spacing.
  - Glass can't sample other glass, so nearby glass should share one container.

  Source: [Apple docs](https://developer.apple.com/documentation/swiftui/applying-liquid-glass-to-custom-views); [WWDC25 323](https://developer.apple.com/videos/play/wwdc2025/323/)
- **Performance.** Too many glass containers, or effects outside containers, degrade performance; Apple says to limit the number of glass effects on screen at once — [Apple docs](https://developer.apple.com/documentation/swiftui/applying-liquid-glass-to-custom-views)
- **HIG change log.** Liquid Glass guidance was added to the HIG Motion page on 2025-09-09 — [HIG Motion](https://developer.apple.com/design/human-interface-guidelines/motion). Buttons followed on 2025-12-16 — [HIG Buttons](https://developer.apple.com/design/human-interface-guidelines/buttons)
- **iOS 27 (WWDC 2026, 2026-06-08), per press.**
  - Glass diffuses complex content behind it better, for readability.
  - A Settings slider runs from ultra clear to fully tinted.
  - Darker edges and brighter specular highlights add depth.
  - A uniform toolbar appears at the top when content scrolls under floating bars.
  - Apps already using Liquid Glass get many of these changes without recompiling.
  - Glass adapts to Reduce Transparency and Increase Contrast.

  Source: [MacRumors, 2026-06-10](https://www.macrumors.com/2026/06/10/how-liquid-glass-is-changing-in-ios-27/). The slider answered a year of readability complaints, and earlier reports describe it as replacing an on/off choice — [TweakTown](https://www.tweaktown.com/news/112090/apple-is-adding-a-liquid-glass-slider-in-ios-27-after-a-year-of-user-complaints-about-readability/index.html) (press)

### Inferences
What Roblox GuiObjects can imitate without blur or shaders:
1. **Glow from the touch point.**
   - A soft radial highlight sprite (an ImageLabel) at the touch position grows and fades over about 150–300 ms.
   - The pressed control's UIStroke brightens (lower Transparency, lighter Color).
   - Neighbouring slots get a weaker glow 30–60 ms later, echoing Apple's glow spreading onto nearby glass.
   - A new sprite counts as an upload under the project's rules. A UIGradient on the control (linear only) can fake a moving highlight band with no new image.
2. **Gel and flex.** Use a spring on Size with a slight anisotropic squash while held (a little wider and shorter), then a bouncy release; or UIScale for a uniform press. Apple says its interactive glass scales and bounces, but not in which direction it scales.
3. **Lift.** On press, grow slightly and deepen a 9-slice shadow. This is the opposite metaphor from the HUD's 0.9 shrink, which reads as a physical push button. Pick one metaphor per family of controls.
4. **Materialize rather than fade.** Combine a small scale-up (for example 0.96→1) with transparency and a brighter stroke, instead of a plain fade.
5. **Morph from the source.** Windows, menus and confirm dialogs open out of the button that summoned them: start at the button's rect and corner radius, spring to the window's rect, and shrink back into the button on close. This is Apple's iOS 26 rule and WWDC18's "leave the way you came".
6. **Thicker when bigger.** Give large panels more opaque fills and stronger shadows. Give small chips a dim backing plate for legibility over the 3D scene, as Apple's Clear variant requires a dimming layer.
7. **Concentric corners.** For UICorner, inner radius = outer radius − padding. Buttons near the screen edge become capsules (radius = half the height).
8. **Scroll edges without blur.** A UIGradient transparency fade at list edges replaces a hard divider.
9. **Restraint.** Tint only the primary action, never stack translucent panels (no glass on glass), and switch off elastic overshoot under reduce motion.
10. **Performance.** Even Apple asks for few glass effects at once. On 2–3 GB phones, prefer opaque fills, few overlapping semi-transparent layers, and animate only what's being touched. Android treats blur as optional as well: its dialog blur may be unsupported on weak GPUs or switched off in battery saver, and radii above 50 dp are flagged as expensive — [Android DialogProperties](https://developer.android.com/reference/kotlin/androidx/compose/ui/window/DialogProperties)

### Gaps
- **No interactive-glass numbers.** Apple publishes no numbers for how interactive glass responds: no scale amount or direction, glow timing or spring. "Lift" and "thicker material" are qualitative.
- **iOS 27 sourcing.** The iOS 27 details come from WWDC-week press, not Apple's HIG. Whether iOS 27 shipped as described wasn't checked. The latest Motion change-log entry is still 2025-09-09, and Sheets' is 2026-03-24.

## 6. Google: what is the Material 3 motion system (easing and duration tokens) and the 2025 Material 3 Expressive spring ("motion physics") system?

### Takeaway
Material 3 motion has two layers.
1. **The original easing and duration tokens.** Emphasized and Standard curves, each with accelerate and decelerate versions, and a duration ladder from 50 to 1000 ms. Duration should grow with the area an animation covers.
2. **The M3 Expressive spring system (unveiled May 2025).** Springs come in two families:
   - *Spatial* springs move position, size and shape, and may overshoot.
   - *Effects* springs change colour and opacity, and are critically damped.

   Each family has three speeds: *fast* for small components such as buttons and switches, *default* for surfaces covering part of the screen such as bottom sheets and drawers, and *slow* for full-screen motion. There are two schemes. *Standard* (spatial damping ratio 0.9) is for utilitarian UI. *Expressive* (spatial damping ratio 0.6–0.8) is recommended for prominent UI. Google backs Expressive with 46 studies and more than 18,000 participants.

### Cited Findings
- **Duration tokens (ms).** Short1–4: 50 / 100 / 150 / 200. Medium1–4: 250 / 300 / 350 / 400. Long1–4: 450 / 500 / 550 / 600. ExtraLong1–4: 700 / 800 / 900 / 1000 — [Compose MotionTokens.kt](https://raw.githubusercontent.com/androidx/androidx/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/tokens/MotionTokens.kt)
- **Easing tokens (cubic-bezier).** In Compose, Emphasized has the same control points as Standard because a single cubic can't hold its shape (next finding) — [Compose MotionTokens.kt](https://raw.githubusercontent.com/androidx/androidx/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/tokens/MotionTokens.kt)

  | Token | Control points |
  |---|---|
  | Emphasized | (0.2, 0, 0, 1) |
  | EmphasizedDecelerate | (0.05, 0.7, 0.1, 1) |
  | EmphasizedAccelerate | (0.3, 0, 0.8, 0.15) |
  | Standard | (0.2, 0, 0, 1) |
  | StandardDecelerate | (0, 0, 0, 1) |
  | StandardAccelerate | (0.3, 0, 1, 1) |
  | Legacy | (0.4, 0, 0.2, 1) |
  | LegacyAccelerate | (0.4, 0, 1, 1) |
  | LegacyDecelerate | (0, 0, 0.2, 1) |
  | Linear | (0, 0, 1, 1) |
- **Usage (MDC-Android).** MDC-Android defines Emphasized as a two-segment path, `M 0,0 C 0.05,0 0.133333,0.06 0.166666,0.4 C 0.208333,0.82 0.25,1 1,1`.
  - The *emphasized* family is for common, M3-styled animations: Emphasized when the motion begins and ends on screen, EmphasizedDecelerate when entering, EmphasizedAccelerate when exiting.
  - The *standard* family is for utility-focused animations, with the same enter and exit split.
  - Linear is for simple motion without stylization.
  - Duration should increase with the area or distance an animation covers.

  Source: [MDC-Android Motion.md](https://raw.githubusercontent.com/material-components/material-components-android/master/docs/theming/Motion.md)
- **Springs in MDC-Android (version 1.13.0 and later).** There are six spring attributes.
  - *Spatial* springs are for things that move on screen.
  - *Effects* springs are for colour and opacity, and they avoid overshoot because a background's alpha shouldn't bounce above 100%.
  - *Fast* is for small components such as switches and buttons, *slow* for full-screen animations and transitions, and *default* for everything in between, such as a bottom sheet or nav drawer covering part of the screen.

  | Attribute | Damping ratio | Stiffness |
  |---|---|---|
  | FastSpatial | 0.9 | 1400 |
  | DefaultSpatial | 0.9 | 700 |
  | SlowSpatial | 0.9 | 300 |
  | FastEffects | 1 | 3800 |
  | DefaultEffects | 1 | 1600 |
  | SlowEffects | 1 | 800 |

  Source: [MDC-Android Motion.md](https://raw.githubusercontent.com/material-components/material-components-android/master/docs/theming/Motion.md)
- **Compose `MotionScheme`.**
  - A motion scheme provides every animation spec for a Material theme.
  - Spatial specs are for animations that change shape or bounds; effects specs for those that don't, such as colour.
  - *Standard* is Material's basic scheme for utilitarian UI, with what Google calls a linear motion feel.
  - *Expressive* is the recommended scheme for prominent UI, described as visually engaging.
  - Every spec is a `spring(dampingRatio, stiffness)`.

  Source: [Compose MotionScheme.kt](https://raw.githubusercontent.com/androidx/androidx/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/MotionScheme.kt)
- **Expressive scheme tokens (v0_14_0)** — [ExpressiveMotionTokens.kt](https://raw.githubusercontent.com/androidx/androidx/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/tokens/ExpressiveMotionTokens.kt)

  | Spring | Damping ratio | Stiffness |
  |---|---|---|
  | Spatial fast | 0.6 | 800 |
  | Spatial default | 0.8 | 380 |
  | Spatial slow | 0.8 | 200 |
  | Effects fast | 1.0 | 3800 |
  | Effects default | 1.0 | 1600 |
  | Effects slow | 1.0 | 800 |
- **Standard scheme tokens (v0_14_0).** Spatial fast 0.9 / 1400, default 0.9 / 700, slow 0.9 / 300. The effects springs match Expressive (3800 / 1600 / 800 at 1.0). These are the same values MDC-Android ships — [StandardMotionTokens.kt](https://raw.githubusercontent.com/androidx/androidx/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/tokens/StandardMotionTokens.kt)
- **Components drive the scheme.** Snackbars fade in with FastEffects and scale from 0.8 to 1 with FastSpatial — [Compose SnackbarHost.kt](https://raw.githubusercontent.com/androidx/androidx/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/SnackbarHost.kt). A pressed button in a ButtonGroup widens by 15% of its width (`ExpandedRatio = 0.15f`) while its neighbours compress, animated with FastSpatial — [Compose ButtonGroup.kt](https://raw.githubusercontent.com/androidx/androidx/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/ButtonGroup.kt)
- **The research behind M3 Expressive.**
  - Scale: 46 studies with more than 18,000 participants, using eye tracking, surveys, focus groups, experiments and usability tests.
  - Preference: every age group preferred expressive designs, up to 87% of 18–24-year-olds, with a sizeable minority preferring calmer versions.
  - Speed: key elements were spotted up to 4× faster; an enlarged Send button was found 4× faster.
  - Age: people over 45 spotted key elements as fast as younger people.
  - Accessibility: larger buttons and high-contrast containment helped people with varying movement and visual abilities.
  - Cautions: breaking basic interaction patterns hurt usability (unstructured album art, removing text labels); context matters (banking); clarity comes before emotion; and the style's benefits shrank where users weren't used to it.

  Source: [Google Design: Expressive Design research](https://design.google/library/expressive-material-design-google-research)
- **Timeline (press).** M3 Expressive was unveiled at The Android Show: I/O Edition in May 2025, with Android 16 — [Android Central](https://www.androidcentral.com/apps-software/android-os/the-android-show-i-o-edition-everything-that-was-announced-from-android-16-to-android-xr). Android 17, previewed in May 2026, builds on it with more blur in system UI, which reporters stress isn't Apple-style Liquid Glass — [Sammyfans](https://www.sammyfans.com/2026/05/17/android-17-ui-blur-is-different-from-apples-liquid-glass-design/amp/), [AndroidSage](https://www.androidsage.com/2026/05/13/google-material-3-expressive-redesign-with-gemini-intelligence-for-android/)

### Inferences
- **Material springs in Apple's terms** (duration = 2π/√stiffness, bounce = 1 − damping ratio):

  | Spring | Duration | Bounce | Peak overshoot |
  |---|---|---|---|
  | Expressive spatial fast | ≈0.22 s | 0.4 | ≈9.5% |
  | Expressive spatial default | ≈0.32 s | 0.2 | ≈1.5% |
  | Expressive spatial slow | ≈0.44 s | 0.2 | ≈1.5% |
  | Standard spatial fast | ≈0.17 s | 0.1 | ≈0.15% |
  | Standard spatial default | ≈0.24 s | 0.1 | ≈0.15% |
  | Standard spatial slow | ≈0.36 s | 0.1 | ≈0.15% |
  | Effects fast / default / slow | ≈0.10 / 0.16 / 0.22 s | 0 | 0% |

  Google's springs are quicker than Apple's 0.5 s presets. Expressive's fast spatial spring sits right at the bounce (0.4) where Apple says springs start to look exaggerated, and Google keeps it for small components.
- **A practical split for the HUD.** Drive position, size and scale with a spatial spring chosen by the size of what moves: a button press uses fast, a side panel or bottom sheet default, a full-screen shop slow. Drive transparency, colour and stroke with a separate critically damped effects spring (about 0.1–0.2 s), so fades never bounce.
- **If tweens are used.** The token ladder gives a sanity range: about 100–200 ms for small elements, 250–400 ms for medium ones and 450–600 ms for large or full-screen ones. Use emphasized decelerate (0.05, 0.7, 0.1, 1) for entering and emphasized accelerate (0.3, 0, 0.8, 0.15) for exiting. Roblox's EasingStyle enums don't include arbitrary cubic-beziers. An exact match needs a Luau bezier evaluator; Quint or Exponential Out are rough stand-ins for emphasized decelerate (not checked against Roblox docs here).
- **Age coverage.** The research found 18–24-year-olds the most enthusiastic and older users helped by larger targets. The HUD's 10–15-year-old players aren't covered (Gaps).

### Gaps
- **No M3 site prose.** m3.material.io couldn't be read, so Google's own wording on the physics system, such as which scheme each component uses or any published response or overshoot limits, comes from code comments and the MDC-Android doc rather than the M3 site.
- **Inconsistencies in MDC-Android's doc.** Its fade-pattern table lists Short1 as 75 ms and the container transform's Long1 as 300 ms, while its token list gives 50 ms and 450 ms.
- **No under-18 data.** The M3 Expressive write-up reports no research with under-18 participants.

## 7. Google: what are Material and Android's touch feedback, touch targets, text sizes and touch timing constants?

### Takeaway
Material's press feedback has three parts:
- A *state layer*: a pressed overlay at 10% opacity of the content colour (hover 8%, focus 10%, dragged 16%).
- A *ripple*: fades in over 75 ms, spreads over 225 ms, and fades out over 150 ms only after release.
- In Expressive, *size changes* on a fast spatial spring: a pressed button in a group widens 15% while its neighbours shrink.

Touch targets are at least 48×48 dp. Android's input constants:
- A touch is judged a tap or a scroll within 100 ms.
- The pressed state shows for at least 64 ms.
- A long press is 400 ms.
- A double tap is two taps 40–300 ms apart.
- Touch slop is 8 dp.

### Cited Findings
- **State layer opacities (StateTokens v0_210).** Hover 0.08, focus 0.10, pressed 0.10, dragged 0.16 — [Compose StateTokens.kt](https://raw.githubusercontent.com/androidx/androidx/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/tokens/StateTokens.kt)
- **Ripple (Compose).**
  - Fade-in: 75 ms, linear.
  - Radius and centre: 225 ms, FastOutSlowIn.
  - Fade-out: 150 ms, linear. It starts only after the press is released *and* the fade-in has finished.
  - Start radius: 0.3 × the largest dimension in code, although a comment cites a spec of 60%.

  Source: [Compose RippleAnimation.kt](https://raw.githubusercontent.com/androidx/androidx/androidx-main/compose/material/material-ripple/src/commonMain/kotlin/androidx/compose/material/ripple/RippleAnimation.kt)
- **Expressive press.** ButtonGroup widens the pressed child by 15% and compresses its neighbours, on FastSpatial — [Compose ButtonGroup.kt](https://raw.githubusercontent.com/androidx/androidx/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/ButtonGroup.kt)
- **Touch targets.** Each interactive element needs a touch target of at least 48×48 dp, and larger is better. Material's built-in Compose components (Button, IconButton, ListItem) enforce it; custom elements must set it themselves — [Android accessibility](https://developer.android.com/guide/topics/ui/accessibility/apps)
- **Text contrast.** Text smaller than 18 sp, or bold and smaller than 14 sp, needs at least 4.5:1. All other text needs at least 3:1 — [Android accessibility](https://developer.android.com/guide/topics/ui/accessibility/apps)
- **Type scale (v0_103)** — [Compose TypeScaleTokens.kt](https://raw.githubusercontent.com/androidx/androidx/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/tokens/TypeScaleTokens.kt)

  | Role | Large (sp size / line) | Medium | Small |
  |---|---|---|---|
  | Display | 57 / 64 | 45 / 52 | 36 / 44 |
  | Headline | 32 / 40 | 28 / 36 | 24 / 32 |
  | Title | 22 / 28 | 16 / 24 | 14 / 20 |
  | Body | 16 / 24 | 14 / 20 | 12 / 16 |
  | Label | 14 / 20 | 12 / 16 | 11 / 16 |
- **AOSP `ViewConfiguration` defaults** — [ViewConfiguration.java](https://raw.githubusercontent.com/aosp-mirror/platform_frameworks_base/main/core/java/android/view/ViewConfiguration.java)
  - DEFAULT_LONG_PRESS_TIMEOUT: 400 ms.
  - TAP_TIMEOUT: 100 ms, the wait to tell a tap from a scroll.
  - DOUBLE_TAP_TIMEOUT: 300 ms; DOUBLE_TAP_MIN_TIME: 40 ms.
  - PRESSED_STATE_DURATION: 64 ms.
  - TOUCH_SLOP: 8 dp; DOUBLE_TAP_SLOP: 100 dp; PAGING_TOUCH_SLOP: 16 dp.
  - Fling velocity: 50–8000 dp/s.
  - SCROLL_FRICTION: 0.015.
  - MULTI_PRESS_TIMEOUT: 300 ms.
- **When a press cancels.** On a move, the framework checks whether the finger is still inside the view's bounds expanded by the touch slop, and clears the pressed state when it isn't — [AOSP commit, GitLab mirror](https://gitlab.e.foundation/e/os/android_frameworks_base/-/commit/57b867f3f568b026833c6208afdeff2168838ffd). This is from a source fragment and a search summary, so treat the detail as provisional.

### Inferences
- **Overlay plus scale.** Material's press is a 10% colour overlay plus a ripple whose 75 ms fade-in lands inside Nielsen's 0.1 s. Combine an overlay or brightness change with the HUD's scale press, so the press stays visible around a thumb that hides the button's centre.
- **Minimum visible press.** Android's 64 ms pressed-state duration says a press should stay visible even after a very quick tap. At 30 fps that's about 2 frames; a HUD that shows and clears the press in the same frame can make a tap invisible.
- **Slop compared.** Android keeps a press only within the bounds plus 8 dp, much tighter than UIKit's measured ~70 pt. The HUD's 28 px falls between the two.
- **Scrolling lists.** Inside a scrollable list, Android waits up to 100 ms before treating a touch as a tap, so a scroll doesn't flash a button. Outside scrollers, highlight at once.

### Gaps
- **Unread M3 specifics.** Material's M3 guidance on spacing between touch targets and the M3 Expressive shape-morph-on-press values couldn't be read (the M3 site was unreadable).
- **Long-press history.** The source doesn't say in which Android release the long-press default became 400 ms.

## 8. Google: predictive back, dialogs vs bottom sheets vs full-screen dialogs, and snackbar and toast durations

### Takeaway
Android's back gesture previews its result.
- **Full-screen surfaces** shrink from 100% to 90% as the finger moves, and cross-fade to the destination at 35% progress.
- **Shared-element surfaces** detach from the edge, shift up to (width/20 − 8) dp, and keep an 8 dp margin. Gesture progress is fed through a decelerate curve so the start reads clearly.
- **Flings** run a little further toward the full preview before committing.
- **Cancelling** springs everything back quickly.

Dialogs dismiss on Back and on an outside tap by default. Modal bottom sheets dismiss on swipe, scrim tap, an explicit control or Back. Snackbars stay 4–10 s by design (Compose: Short 4 s, Long 10 s, stretched for accessibility). Toasts last about 2 s and 3.5 s.

### Cited Findings
- **What predictive back is.** People preview where a back swipe will take them before committing or cancelling. Apps that opt in get back-to-home, cross-activity and cross-task animations, and MDC-Android 1.10.0-alpha02 and later animates bottom sheets, side sheets and search — [Android predictive back design](https://developer.android.com/design/ui/mobile/guides/patterns/predictive-back)
- **Full-screen surfaces.**
  - The inner area shrinks as the gesture goes on, and past the commit threshold the content swaps with a fade-through.
  - Exit scale goes from 100% to 90% and enter scale from 110% to 100%.
  - The exit fade reaches 0% by 35% progress, and the enter fade starts at 35%, so nothing shows at that instant.
  - The interpolator (0.1, 0.1, 0, 1) matches System UI and makes the screen leave quickly.
  - On cancel, the contents return quickly to their original size.

  Source: [Android predictive back design](https://developer.android.com/design/ui/mobile/guides/patterns/predictive-back)
- **Shared-element and custom transitions.**
  - Margins are 5% of the width on each side.
  - The maximum x shift is ((screen width / 20) − 8) dp, for example 56 dp on a 1280 dp screen. The maximum y shift is ((available height / 20) − 8) dp.
  - The minimum scale is 90%, with an 8 dp gap kept from the edge. Never scale down more than 50% when shifting off screen.
  - Feed gesture progress through STANDARD_DECELERATE (0, 0, 0, 1), so the start of the gesture is the most visible part.
  - A fling's velocity is absorbed by briefly animating toward the maximum preview before the commit animation; stronger flings show more of it.
  - A subtle overshoot can absorb the spring tension built up during the gesture.
  - Don't make the item look as if the swipe throws it away in the swipe's direction.
  - Keep touch targets out from under the system gesture insets.

  Source: [Android predictive back design](https://developer.android.com/design/ui/mobile/guides/patterns/predictive-back)
- **Dialogs (Compose).** `DialogProperties(dismissOnBackPress = true, dismissOnClickOutside = true, usePlatformDefaultWidth = true, …)`: by default both Back (or Escape) and a click outside call `onDismissRequest`. There's an optional `scrimAlpha`. On blur, Google suggests about 10 dp for blur-behind and about 30 dp for a frosted window background, warns that radii above 50 dp significantly hurt performance, and notes blur may be unsupported on weak GPUs or turned off in battery saver (Android 12 and later) — [DialogProperties](https://developer.android.com/reference/kotlin/androidx/compose/ui/window/DialogProperties)
- **Modal bottom sheets (Compose).** `ModalBottomSheetProperties` has `shouldDismissOnBackPress` and `shouldDismissOnClickOutside` (the scrim) — [composables.com API mirror](https://composables.com/jetpack-compose/androidx.compose.material3/material3/classes/ModalBottomSheetProperties) (search summary). Older Material guidance says a modal sheet closes on a downward swipe, a scrim tap, an explicit close control or Back — [material.io bottom sheets](https://material.io/components/sheets-bottom) (Material 2-era, search summary)
- **Don't rely on swipe alone.** NN/g advises against swipe-only bottom sheets: a grab bar near the top risks pulling down the system's notification panel, so keep a visible close control — [NN/g](https://www.nngroup.com/articles/bottom-sheet/) (search summary)
- **Snackbar, Compose.** `SnackbarDuration` is Short = 4000 ms, Long = 10000 ms, or Indefinite (until dismissed or its action is tapped). The time is adjusted by `AccessibilityManager.calculateRecommendedTimeoutMillis`, accounting for icons, text and, if it has an action, controls — [Compose SnackbarHost.kt](https://raw.githubusercontent.com/androidx/androidx/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/SnackbarHost.kt)
- **Snackbar, Views.** MDC-Android's LENGTH_SHORT is 1500 ms and LENGTH_LONG 2750 ms — [SnackbarManager.java](https://raw.githubusercontent.com/material-components/material-components-android/master/lib/java/com/google/android/material/snackbar/SnackbarManager.java)
- **Snackbar, design guidance.** Snackbars should disappear automatically after no less than 4 s and no more than 10 s — [material.io snackbars](https://material.io/components/snackbars) (search summary; repeated by secondary sites)
- **Toast.** LENGTH_SHORT is about 2000 ms and LENGTH_LONG about 3500 ms (NotificationManagerService's SHORT_DELAY and LONG_DELAY). Apps can't choose other values — [Stack Overflow archive](https://kiwix.lema.org/stackoverflow.com_en_all_2023-11/questions/7965135/what-is-the-duration-of-a-toast-length-long-and-length-short), [notes on Toast source](https://github.com/bboylin/MyNotebook/blob/master/part1/toast%E6%BA%90%E7%A0%81%E5%88%86%E6%9E%90.md) (secondary)

### Inferences
- **Default dismissal for HUD windows.** Back, Esc and an outside tap close ordinary windows, as Android's defaults do. Turn outside-tap off for windows holding unsaved choices or a pending spend. Full-screen windows get an explicit close.
- **Drag-to-close à la predictive back.**
  1. The window follows the finger, shrinking toward 0.9 with a decelerate mapping.
  2. Past a threshold, a release commits the close.
  3. Released early, the window springs back quickly.
  4. A fling carries further before committing.
- **HUD notices.** Use about 4 s for plain notices and about 10 s for ones with an action, longer when accessibility needs it. For anything that must be read or acted on, Apple prefers an explicit dismiss to a timer.

### Gaps
- **M3 dialog rules.** With the M3 site unreadable, Google's own M3 wording on when to use a basic dialog, a full-screen dialog or a bottom sheet, and which can't be dismissed via the scrim, wasn't captured.
- **Weak confirmation of durations.** The 4–10 s rule was confirmed only through search summaries of material.io and secondary sites. The Toast numbers come from older analyses of AOSP and weren't checked for Android 16 or 17.

## 9. Google: Android's haptics principles and HapticFeedbackConstants

### Takeaway
Android's haptics guidance comes down to five rules:
- Less is more.
- Prefer crisp, clear haptics, and choose none over buzzy ones.
- Use the action constants (`HapticFeedbackConstants`), which keep the system consistent and fall back gracefully.
- Scale strength to importance and inversely to frequency.
- Design haptics together with the visuals and sound.

A good key click lasts 10–20 ms, but a weak actuator can ring for another 20–50 ms, so avoid old-style one-shot vibrations.

### Cited Findings
- **Less is more.** Too much vibration annoys, can numb the hand and distracts, and it leads people to switch haptics off entirely — [Android haptics principles](https://developer.android.com/develop/ui/views/haptics/haptics-principles)
- **Uses.** Haptics notify people of events, confirm a state change after an action (button click, unlock, fingerprint accepted or rejected), and delight (scroll feedback, a slider snapping, effects synced with animation, sound and games) — [Android haptics principles](https://developer.android.com/develop/ui/views/haptics/haptics-principles)
- **Three kinds of haptics.**
  - *Clear*: crisp, discrete, like a physical button.
  - *Rich*: wider-bandwidth actuators or sequenced primitives, for flutter, surface texture, wobble or heaviness. Fewer devices support it, so plan a fallback.
  - *Buzzy*: noisy, ringing, with a tingling after-effect; typical of low-end actuators.

  Source: [Android haptics principles](https://developer.android.com/develop/ui/views/haptics/haptics-principles)
- **Buzzy or nothing.** Offered buzzy haptics or none for touch feedback, choose none. A buzzy fallback is acceptable only for attention-grabbing events such as an incoming call — [Android haptics principles](https://developer.android.com/develop/ui/views/haptics/haptics-principles)
- **Guidelines.**
  - Use `HapticFeedbackConstants` first: they stay consistent with the system, fall back on weak devices, and help accessibility. Then use `VibrationEffect` predefined effects and composition primitives.
  - Tie strength to importance and frequency. Very frequent events (scrolling, moving a text handle) get very subtle haptics; important ones (refresh, submit) get stronger ones.
  - Ramp the amplitude up as an interaction nears its target.
  - Be consistent within the app and with the system.
  - Co-design haptics with visuals and audio. Haptics out of sync feel unsettling or make the actuator seem broken.
  - Avoid legacy one-shot vibrations.

  Source: [Android haptics principles](https://developer.android.com/develop/ui/views/haptics/haptics-principles)
- **Key-click length.** A good key-click haptic lasts 10–20 ms, but the actuator may ring for another 20–50 ms after a 20 ms input — [Android haptics principles](https://developer.android.com/develop/ui/views/haptics/haptics-principles)
- **Constants by API level.** SEGMENT_FREQUENT_TICK is meant to be very soft and may do nothing on devices that can't vibrate softly. Since API 33, only privileged apps can ignore the user's touch-feedback setting (FLAG_IGNORE_GLOBAL_SETTING was deprecated) — [HapticFeedbackConstants](https://developer.android.com/reference/android/view/HapticFeedbackConstants)

  | API level | Constants |
  |---|---|
  | 3 | LONG_PRESS |
  | 5 | VIRTUAL_KEY |
  | 8 | KEYBOARD_TAP |
  | 21 | CLOCK_TICK |
  | 23 | CONTEXT_CLICK |
  | 27 | KEYBOARD_PRESS, KEYBOARD_RELEASE, VIRTUAL_KEY_RELEASE, TEXT_HANDLE_MOVE |
  | 30 | CONFIRM, REJECT, GESTURE_START, GESTURE_END |
  | 34 | TOGGLE_ON, TOGGLE_OFF, DRAG_START, GESTURE_THRESHOLD_ACTIVATE, GESTURE_THRESHOLD_DEACTIVATE, SEGMENT_TICK, SEGMENT_FREQUENT_TICK, NO_HAPTICS |

### Inferences
- **Apple and Android equivalents.**

  | Apple | Android |
  |---|---|
  | Selection | SEGMENT_TICK, CLOCK_TICK |
  | Notification Success | CONFIRM |
  | Notification Error | REJECT |
  | Toggle (switch) | TOGGLE_ON, TOGGLE_OFF |
  | Long press | LONG_PRESS |
  | Hold reaches or falls back past its threshold | GESTURE_THRESHOLD_ACTIVATE, GESTURE_THRESHOLD_DEACTIVATE |
  | Pick up for dragging | DRAG_START |
  | Light Impact (approximate) | VIRTUAL_KEY, KEYBOARD_TAP |
  | Heavier Impact | Composition primitives |
- **Low-end Android phones.** On 2–3 GB phones, which often have weak actuators, the guidance points to skipping touch haptics where they'd be buzzy, keeping any vibration to about 20 ms or less, and never using long buzzes for UI.
- **Player control.** On API 33 and later the system's touch-feedback setting binds ordinary apps. A game should also offer its own toggle (Apple: make haptics optional).

### Gaps
- **Roblox's haptics API.** Roblox's own phone-vibration API (HapticService or haptic effects), and whether it maps to these constants, wasn't researched.

## 10. Samsung One UI: one-handed reachability, motion, haptics, sound, and what makes it feel distinct

### Takeaway
One UI's signature is screen geography. The top of the screen is a *viewing area* of titles and content people only look at. Everything people touch sits below, in the *interaction area*, within thumb reach on large phones.

Its motion has none of Apple's or Google's spring vocabulary:
- One fast-out, slow-settle curve, (0.22, 0.25, 0, 1).
- Hard bounds of 100 ms (the shortest motion people can recognize) to 500 ms (so motion never holds up the next task).
- Linear only for opacity, and ease-in for exits.
- Depth by dimming or blurring what's behind.

Haptics should feel like a gentle click, never overstimulating. Sounds are soft and sine-based, used only when needed, short for frequent events, and distinct for confirm vs cancel.

### Cited Findings
- **Principles.**
  - *Focus on the task at hand*: simple designs and short user journeys.
  - *Interact naturally*: a viewing area at the top and an interaction area below, so buttons stay within reach even on large screens.
  - *Be visibly comfortable*: dark mode to cut eye fatigue and glare, a high-contrast keyboard, and variable font sizes and styles.
  - *Make things responsive*: controls in reach on any screen size, with layouts adapting to device and user.

  Source: [One UI overview](https://developer.samsung.com/one-ui/index.html)
- **Layout.** The top viewing area holds titles and content people look at but don't touch, with wide margins and centred text, and touch components are kept out of it. The rest of the screen is the interaction area, where actionable components are grouped in a logical order. The text gives no proportions; they appear only in diagrams — [One UI basic layout](https://developer.samsung.com/one-ui/layout/basic.html)
- **2020 interview (One UI 2).**
  - Most tasks can be completed in the lower part of the screen.
  - The stated core principle is everyday simplicity.
  - Compact pop-ups and fewer default camera modes cut distraction.
  - A darkening filter on wallpaper, and an algorithm that picks the most legible clock colour, aid comfort.
  - The settings icon trembles to signal an update in progress.

  Source: [Samsung Mobile Press, 2020-06-11](https://samsungmobilepress.com/articles/interview-how-designers-have-made-one-uis-usability-even-better-for-galaxy-users)
- **Drift from one-handed design.** A commentator argues One UI 6 moved away from one-handed reach, for example with quick toggles near the top, though a one-handed mode remains — [SamMobile](https://sammobile.com/news/everything-about-one-handed-mode-samsung-one-ui-6-0) (search summary; opinion)
- **Motion intro.** Motion engages people emotionally and explains functions and processes. It's based on how the user touches the screen, should happen instantly and respond naturally, and should be smooth and uninterrupted — [One UI motion intro](https://developer.samsung.com/one-ui/motion/intro.html)
- **Motion basics.**
  - *Curve*: the One UI Basic Path Interpolator, (0.22, 0.25, 0.00, 1.00), starts fast and slows to settle.
  - *Duration*: at least 100 ms, the shortest recognizable motion, and at most 500 ms, so motion doesn't interfere with the next task. Within that range, duration depends on the object's size and how much it changes.
  - *Linear* only for transparency changes; never for movement, rotation or scale.
  - *Ease-in* when the start is visible and the end isn't, such as an element leaving or fading.
  - *Ease-out* when the slowdown should be visible, but not for exits.
  - *Ease-in-out* only when the whole motion should be visible, and not when the duration is short for the distance travelled.
  - *Depth*: elements move aside to reveal what's beneath (Always On Display moving aside for the lock screen), and the previous UI dims or blurs back when a new one opens.
  - *Cross-fades*: images overlap as they swap; text swaps in sequence, the old fully gone before the new fades in.
  - Consistent rules make results predictable, and touches, even subtle ones, get an immediate response.

  Source: [One UI motion basics](https://developer.samsung.com/one-ui/motion/basic.html)
- **Haptics.**
  - Haptics aim at usability and an emotional connection.
  - They're designed around human perception: detection threshold, discrimination of intensity, frequency range, and how duration changes the threshold.
  - They should be crisp and refined, never overstimulating, and feel like a gentle click on touch.
  - Uses: keyboard (distinct for Delete, Space and function keys), time-picker scrolling, vibrate mode (a ball-bounce feel), fingerprint failure (two quick vibrations), errors, camera zoom, shutter and mode change (an analogue feel), and switches (direction and duration mimic a physical switch).
  - A haptic's timing and nuance should match the visual movement it accompanies.
  - The page gives no numbers.

  Source: [One UI haptic](https://developer.samsung.com/one-ui/sound-and-haptic/haptic.html)
- **Sound.**
  - Sound design weighs the type and importance of the information, the pitch and how often the sound plays, and where it will be heard. It should avoid listener fatigue.
  - Sound conveys essentials and draws attention when people aren't looking.
  - Feedback sounds respond immediately, to cut mistakes and build trust.
  - Keyboard sounds are short and tuned against fatigue.
  - Input and cancel/delete sounds are distinct.
  - Sounds play only when necessary, and blend with motion and haptics.
  - Timbres are sine waves, for soft, clean, restrained, deep tones, in one consistent family (notifications, charging, mode changes, low battery). Themes: Galaxy, Calm, Retro, Fun.

  Source: [One UI sound](https://developer.samsung.com/one-ui/sound-and-haptic/sound.html)
- **One UI 8.5 (2026).** It added subtle new haptic effects (for example on the volume slider) and reportedly smoother home animations. A beta tester said it borrows bounce and feedback ideas from Pixel's Material 3 — [SamMobile](https://www.sammobile.com/news/what-a-nice-surprise-one-ui-8-5-adds-subtle-new-haptic-effects/) (press and community reports, unverified)

### Inferences
- **What makes One UI distinct.**
  1. Its geography: big airy headers to look at, and everything to touch at the bottom.
  2. A single fast-out, slow-settle curve with hard 100–500 ms bounds instead of springs.
  3. Depth made by dimming or blurring what's behind.
  4. Restrained, sine-based sounds and gentle-click haptics.
- **A landscape-phone HUD.** The equivalent is keeping frequent controls in the thumb arcs at the bottom corners, and putting read-only information (scores, depth, quests) at the top.
- **A timing guard.** The 100–500 ms window works as a guard for any HUD tween. A spring whose perceptual duration exceeds about 0.5 s would break Samsung's ceiling.
- **Curve family.** One UI's curve (0.22, 0.25, 0, 1) belongs to the same fast-out, slow-settle family as Material's decelerate curves.

### Gaps
- **No numbers.** The pages read give no spring parameters, haptic intensities or durations, touch-target sizes or text sizes.
- **Unread material.** Samsung's One UI design guide PDF (in Korean) wasn't read, and the viewing area's share of the screen appears only in diagrams.

## 11. Across all three: why does feedback under ~100 ms matter, why do springs feel better than fixed-duration curves, and how do they keep motion from feeling slow?

### Takeaway
All three point at the same budget. Show a visible response to touch within about 100 ms, the limit Nielsen gives for feeling instantaneous; Android's 75 ms ripple fade-in and 100 ms tap decision sit inside it, and Apple's call to respond instantly asks for the same. Don't let animation hold up the next action.

The argument for springs is continuity. A spring carries the current velocity into an interruption or a new target, so motion never jerks. Fixed curves either can't take a starting velocity or add together awkwardly.

Motion stays brisk when it's short and front-loaded, gets shorter for smaller and more frequent things, never blocks input, and is cancellable. Specifically:
- Apple says don't wait for a spring to settle.
- Google sizes duration by the distance travelled.
- Samsung caps motion at 500 ms.

### Cited Findings
- **Response-time limits.**
  - About 0.1 s is the limit for feeling that the system reacts instantaneously; no special feedback is needed below it.
  - About 1 s is the limit for an uninterrupted flow of thought, though the feeling of acting directly on the data is lost.
  - About 10 s is the limit for holding attention. Beyond it, show percent-done progress and a clear way to interrupt.
  - The limits come from Miller (1968) and Card et al. (1991); Nielsen's article dates from 1993, updated in 2014.

  Source: [NN/g, Nielsen](https://www.nngroup.com/articles/response-times-3-important-limits/)
- **Apple on latency.** Respond instantly, since lag makes the feel drop off sharply. Use acceleration rather than timers to detect intent. Double-tap support costs single taps about 0.5 s — [WWDC18 803](https://developer.apple.com/videos/play/wwdc2018/803/)
- **Samsung on latency.** Respond immediately to even subtle touches; motion lasts 100–500 ms — [One UI motion basics](https://developer.samsung.com/one-ui/motion/basic.html)
- **Android's latency numbers.**
  - A tap or scroll is decided within 100 ms, and the pressed state shows for 64 ms — [ViewConfiguration.java](https://raw.githubusercontent.com/aosp-mirror/platform_frameworks_base/main/core/java/android/view/ViewConfiguration.java)
  - The ripple fades in over 75 ms — [RippleAnimation.kt](https://raw.githubusercontent.com/androidx/androidx/androidx-main/compose/material/material-ripple/src/commonMain/kotlin/androidx/compose/material/ripple/RippleAnimation.kt)
  - A key-click haptic lasts 10–20 ms — [Android haptics principles](https://developer.android.com/develop/ui/views/haptics/haptics-principles)
- **Why springs.**
  - Springs are continuous from rest and from an initial velocity, keep velocity when retargeted, and take over smoothly from a gesture — [WWDC23 10158](https://developer.apple.com/videos/play/wwdc2023/10158/)
  - Springs merge and retarget while preserving velocity, where timing curves add together — [WWDC23 10156](https://developer.apple.com/videos/play/wwdc2023/10156/)
  - Seamless motion with no sudden changes is built into springs, and they are tuned by response and damping — [WWDC18 803](https://developer.apple.com/videos/play/wwdc2018/803/)
  - Google moved all of Compose Material 3's component motion onto spring-based motion schemes — [Compose MotionScheme.kt](https://raw.githubusercontent.com/androidx/androidx/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/MotionScheme.kt)
  - MDC-Android added a physics motion system (1.13.0) — [MDC-Android Motion.md](https://raw.githubusercontent.com/material-components/material-components-android/master/docs/theming/Motion.md)
  - Predictive back uses a slight overshoot to absorb spring tension built up during a gesture — [Android predictive back design](https://developer.android.com/design/ui/mobile/guides/patterns/predictive-back)
- **Not feeling slow, Apple.**
  - Keep feedback animations brief and precise.
  - Generally avoid adding motion to UI interactions that happen often.
  - Don't make people wait for an animation to finish before they can act, especially one they'll see many times.
  - Games should hold 30–60 fps and let people choose performance or battery settings.
  - (Last changed 2025-09-09; game examples were added 2024-06-10.)

  Source: [HIG Motion](https://developer.apple.com/design/human-interface-guidelines/motion). Also: don't wait for the settling duration — [WWDC23 10158](https://developer.apple.com/videos/play/wwdc2023/10158/). Menus beat action sheets by being shorter, lighter and undimmed — [WWDC20 10205](https://developer.apple.com/videos/play/wwdc2020/10205/). 30 fps strobes on fast motion — [WWDC18 803](https://developer.apple.com/videos/play/wwdc2018/803/)
- **Not feeling slow, Google.** Duration grows with area and traversal; fast springs are for small components — [MDC-Android Motion.md](https://raw.githubusercontent.com/material-components/material-components-android/master/docs/theming/Motion.md). The predictive back curve makes the screen leave quickly — [Android predictive back design](https://developer.android.com/design/ui/mobile/guides/patterns/predictive-back)
- **Not feeling slow, Samsung.** No more than 500 ms, and no ease-in-out when the duration is short for the distance — [One UI motion basics](https://developer.samsung.com/one-ui/motion/basic.html)

### Inferences
- **A HUD timing budget.**
  - A visible response in the next rendered frame after input: about 33 ms at 30 fps, and no more than about 100 ms on a slow frame.
  - The action fires on release.
  - Animation never gates input.
  - Small things settle in about 0.15–0.25 s, panels in about 0.3–0.45 s, and nothing takes longer than about 0.5 s.
- **Bad networks.** On a bad connection the server's answer (to a purchase, say) can take 150–300 ms or more. The press response must not wait for it. If the answer takes longer than about 1 s, Apple's pattern of an activity indicator in the button with a changed label covers the wait.

### Gaps
- **No latency targets.** None of the three publishes its own measured latency target, such as touch-to-photon milliseconds, in the sources read.
- **No child-specific evidence.** No source gave evidence specific to children.

## 12. Across all three: what do they say about reduce motion and accessibility (text scaling, contrast, targets)?

### Takeaway
- **Reduce Motion (Apple).** Cut bounce, scaling, zooming, depth and peripheral motion. Replace slides with fades. Keep motion that tracks the finger. Liquid Glass simply drops its elasticity.
- **Text.** Let it grow to 200%: Apple asks for it, and Android 14 scales fonts up to 200% on a nonlinear curve.
- **Contrast.** 4.5:1 for small text and 3:1 for large or bold text, on both platforms.
- **Targets.** 44×44 pt (minimum 28) on iOS and 48×48 dp on Android.
- **Remove animations (Android).** Android's switch only zeroes the animator scale, so custom animation has to check for it itself.

### Cited Findings
- **Apple's Reduce Motion guidance.**
  - Reduce automatic and repeating animation, including zooming, scaling and peripheral motion.
  - Tighten springs to reduce bounce.
  - Track animations directly to people's gestures.
  - Avoid animating depth changes along the z-axis.
  - Replace x-, y- and z-axis transitions with fades.
  - Avoid animating into and out of blurs.
  - Be careful with fast-moving and blinking animation, which can distract, cause dizziness and in some cases trigger seizures.

  Source: [HIG Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility)
- **Liquid Glass under Reduce Motion.** Some effects become less intense, and elastic behaviour is disabled — [WWDC25 219](https://developer.apple.com/videos/play/wwdc2025/219/)
- **Motion is optional.** Motion mustn't be the only way information arrives — [HIG Motion](https://developer.apple.com/design/human-interface-guidelines/motion)
- **Sustained oscillation (visionOS).** Avoid sustained oscillation, especially around 0.2 Hz, to which people are very sensitive — [HIG Motion](https://developer.apple.com/design/human-interface-guidelines/motion)
- **Apple text.** Let people enlarge text by at least 200% (140% on watchOS). The iOS default size is 17 pt and the minimum 11 pt. Thin custom weights need larger sizes — [HIG Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility)
- **Apple contrast (WCAG AA values).** Text up to 17 pt needs 4.5:1. Text at 18 pt or larger needs 3:1, as does bold text at any size. Provide a higher-contrast scheme when Increase Contrast is on, check light and dark appearances, and don't convey information by colour alone — [HIG Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility)
- **Apple targets and gestures.** Controls default to 44×44 pt with a minimum of 28×28 pt. Use the simplest gestures for frequent actions, and offer a button alongside any swipe — [HIG Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility)
- **Change log.** The Accessibility page was expanded on 2025-03-07, when Dynamic Type guidance moved to the Typography page, and updated again on 2025-06-09 — [HIG Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility)
- **Android targets and contrast.** Targets are at least 48×48 dp. Text needs 4.5:1 below 18 sp, or below 14 sp when bold, and 3:1 otherwise — [Android accessibility](https://developer.android.com/guide/topics/ui/accessibility/apps)
- **Android text scaling.** Android 14 allows font scaling up to 200%, on a nonlinear curve so large text grows less. Developers should use sp, test at the maximum size, and remember that sp values don't add linearly (4 sp + 20 sp may not equal 24 sp), so convert with `TypedValue.applyDimension()` and `deriveDimension()` — [Android 14 features](https://developer.android.com/about/versions/14/features)
- **Android "Remove animations".** The setting sets the animator duration scale to 0. Apps can read `Settings.Global.ANIMATOR_DURATION_SCALE` (0 means motion is reduced), but custom animations can ignore it unless they check — [dev.to, Android animations and reduced motion](https://dev.to/eevajonnapanula/android-animations-and-reduced-motion-2em2), [Inclusive Android Apps](https://buttondown.com/inclusive-android-apps/archive/inclusive-android-apps-8-the-problem-of-animations/) (secondary)
- **Samsung.** Dark mode, a high-contrast keyboard and variable font sizes — [One UI overview](https://developer.samsung.com/one-ui/index.html)
- **Larger and higher-contrast helps.** Larger buttons and high-contrast containment improved usability across movement and visual abilities — [Google Design](https://design.google/library/expressive-material-design-google-research)
- **Timeouts.** Android stretches snackbar timeouts for accessibility — [Compose SnackbarHost.kt](https://raw.githubusercontent.com/androidx/androidx/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/SnackbarHost.kt). Apple prefers explicit dismissal to timers — [HIG Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility)

### Inferences
- **A HUD reduce-motion mode.**
  - Set every spring's bounce to 0 (damping ratio 1) and keep durations short.
  - Replace window slides and zooms with fades or cross-fades.
  - Give press feedback as a change of colour or opacity rather than scale.
  - Drop idle bobbing and pulsing.
  - Keep motion that tracks a drag; Apple explicitly allows it.
- **Text over the ocean.** Text over an unpredictable 3D background needs a backing, either a dim plate or a stroke, to guarantee 4.5:1 for small text.

### Gaps
- **OS settings inside Roblox.** No platform guidance was found on how a game should honour the OS's Reduce Motion setting when its engine, here Roblox, may not expose it.

## 13. Where does the published guidance suggest different numbers from the HUD's current ones?

### Takeaway
The HUD's touch model (press on touch-down, act on release, slide off to cancel) matches Apple's rule exactly, and its 0.52 s hold is within 20 ms of iOS. The guidance differs in seven places:
1. Neither platform publishes a press-shrink. Both lean on overlays, light, and sometimes *growth*, so 0.9 is deeper than anything published for buttons.
2. The 28 px slide-off sits between Android's 8 dp past the bounds and UIKit's measured ~70 pt.
3. The 0.42 s / 0.72 open spring is bouncier than Apple's rule for tap-opened views, and than Material's partial-screen springs (0.32 s / 0.8). It's about as long as Material's full-screen Expressive spring.
4. Opacity should run on a separate, critically damped, fast spring.
5. Haptics and sounds should be rarer and softer than most games use.
6. Text should be allowed to grow to 200%, which the HUD's TextHold rule prevents.
7. The sizes 44 pt and 48 dp are the targets.

### Cited Findings
- **Press on down, act on up.** This matches WWDC18 — [WWDC18 803](https://developer.apple.com/videos/play/wwdc2018/803/). Every custom button needs a press state — [HIG Buttons](https://developer.apple.com/design/human-interface-guidelines/buttons)
- **Published press feedback.** No press-scale factor appears in the sources read. The published feedback includes:
  - Material: a 10% pressed overlay — [StateTokens.kt](https://raw.githubusercontent.com/androidx/androidx/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/tokens/StateTokens.kt) — and a ripple that fades in over 75 ms — [RippleAnimation.kt](https://raw.githubusercontent.com/androidx/androidx/androidx-main/compose/material/material-ripple/src/commonMain/kotlin/androidx/compose/material/ripple/RippleAnimation.kt)
  - Expressive: a pressed button in a group widens by 15% — [ButtonGroup.kt](https://raw.githubusercontent.com/androidx/androidx/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/ButtonGroup.kt)
  - Apple: interactive glass scales, bounces and shimmers — [WWDC25 323](https://developer.apple.com/videos/play/wwdc2025/323/)
  - The 0.8–0.9 figures that do exist are for surfaces, not buttons: a predictive back preview at 90% — [Android predictive back design](https://developer.android.com/design/ui/mobile/guides/patterns/predictive-back) — and snackbars entering from 80% — [SnackbarHost.kt](https://raw.githubusercontent.com/androidx/androidx/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/SnackbarHost.kt)
- **Slide-off.**
  - UIKit: measured at about 70 pt beyond the bounds — [gist](https://gist.github.com/hatfinch/1552915) (community measurement).
  - Android: the bounds plus an 8 dp touch slop — [ViewConfiguration.java](https://raw.githubusercontent.com/aosp-mirror/platform_frameworks_base/main/core/java/android/view/ViewConfiguration.java), [AOSP commit](https://gitlab.e.foundation/e/os/android_frameworks_base/-/commit/57b867f3f568b026833c6208afdeff2168838ffd) (source fragment).
  - Apple: an extra margin around the tap area — [WWDC18 803](https://developer.apple.com/videos/play/wwdc2018/803/). A long press allows 10 pt of drift — [Apple docs](https://developer.apple.com/documentation/uikit/uilongpressgesturerecognizer/allowablemovement)
- **Hold.** iOS 0.5 s — [Apple docs](https://developer.apple.com/documentation/uikit/uilongpressgesturerecognizer/minimumpressduration). Android 400 ms — [ViewConfiguration.java](https://raw.githubusercontent.com/aosp-mirror/platform_frameworks_base/main/core/java/android/view/ViewConfiguration.java)
- **Window springs.**
  - Apple's presets are all 0.5 s, with bounce 0, 0.15 or 0.3 — [Apple docs](https://developer.apple.com/documentation/swiftui/animation/snappy(duration:extrabounce:)).
  - Apple's rule: start at 100% damping, and use about 80% only when the gesture has momentum — [WWDC18 803](https://developer.apple.com/videos/play/wwdc2018/803/). Bounce above about 0.4 looks exaggerated — [WWDC23 10158](https://developer.apple.com/videos/play/wwdc2023/10158/)
  - Material: surfaces covering part of the screen use default spatial springs (Expressive 0.8 / 380, Standard 0.9 / 700), full-screen ones slow spatial springs (0.8 / 200 or 0.9 / 300), and colour and opacity critically damped effects springs (800–3800) — [ExpressiveMotionTokens.kt](https://raw.githubusercontent.com/androidx/androidx/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/tokens/ExpressiveMotionTokens.kt), [StandardMotionTokens.kt](https://raw.githubusercontent.com/androidx/androidx/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/tokens/StandardMotionTokens.kt), [MDC-Android Motion.md](https://raw.githubusercontent.com/material-components/material-components-android/master/docs/theming/Motion.md)
  - Samsung: motion at most 500 ms — [One UI motion basics](https://developer.samsung.com/one-ui/motion/basic.html)
- **Sounds.**
  - Samsung: only when necessary; frequent sounds short and tuned against fatigue; distinct input and cancel sounds; blended with motion and haptics — [One UI sound](https://developer.samsung.com/one-ui/sound-and-haptic/sound.html)
  - Android: separate press and release constants for keys (KEYBOARD_PRESS / KEYBOARD_RELEASE, VIRTUAL_KEY / VIRTUAL_KEY_RELEASE) — [HapticFeedbackConstants](https://developer.android.com/reference/android/view/HapticFeedbackConstants)
  - Apple: pair sounds with matching haptics — [HIG Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility)
- **Reduce motion.** Apple's list — [HIG Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility). Liquid Glass drops its elasticity — [WWDC25 219](https://developer.apple.com/videos/play/wwdc2025/219/)
- **Text.**
  - Apple: at least 200% enlargement, with an iOS default of 17 pt and a minimum of 11 pt — [HIG Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility)
  - Android: 200% — [Android 14 features](https://developer.android.com/about/versions/14/features)
  - Material's smallest label is 11 sp — [TypeScaleTokens.kt](https://raw.githubusercontent.com/androidx/androidx/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/tokens/TypeScaleTokens.kt)
- **Targets.** 44×44 pt (minimum 28×28) — [HIG Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility). 48×48 dp — [Android accessibility](https://developer.android.com/guide/topics/ui/accessibility/apps)
- **Notices.** Material: 4–10 s — [material.io snackbars](https://material.io/components/snackbars) (search summary). Compose: 4 s and 10 s — [SnackbarHost.kt](https://raw.githubusercontent.com/androidx/androidx/androidx-main/compose/material3/material3/src/commonMain/kotlin/androidx/compose/material3/SnackbarHost.kt). Apple prefers explicit dismissal — [HIG Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility)

### Inferences
- **Press shrink to 0.9.** It follows Apple's touch-down timing, but it's deeper than any published figure for buttons; the 0.8–0.9 figures are for whole surfaces entering or previewing back. The platforms' own press cues are overlays, light and sometimes growth (glass lift, a group button widening). Suggestions, which are opinion rather than published numbers:
  - Pair the shrink with an overlay or brightness change of about 10%, so it reads around the thumb.
  - Consider about 0.94–0.96 for large panels and tiles, so they don't look as if they're collapsing.
  - Hold the pressed look for at least about 64 ms (Android's PRESSED_STATE_DURATION), so a 1-frame tap at 30 fps still shows.
- **Slide-off of 28 px.** This is tighter than iOS's measured ~70 pt and looser than Android's 8 dp past the bounds. If it's measured from the touch-down point rather than from the button's edge, a press that starts near one edge cancels sooner than on either platform. Both platforms measure from the bounds. Allowing re-entry to re-press matches Apple.
- **Hold of 0.52 s.** This matches iOS (0.5 s) and is 120 ms slower than Android (0.4 s), which is fine. Mark the threshold with a light haptic (GESTURE_THRESHOLD_ACTIVATE on Android, an Impact on iOS), show visual progress, and play no confirm if the finger slides off first.
- **Open spring (0.42 s, damping 0.72 ≈ bounce 0.28).**
  - It's bouncier than Apple's rule for tap-opened views (damping 1.0) and than Material's spatial springs (0.8 Expressive, 0.9 Standard).
  - Its length falls between Material's Expressive partial-screen spring (≈0.32 s) and full-screen spring (≈0.44 s). For partial-screen windows Material would be about 25% faster.
  - The bounce is defensible for a playful game for 10–15-year-olds: Apple allows bounce for playful UI, and Google's research found expressive design preferred.
  - Raise the damping to about 0.8 if the windows read as wobbly, and to 1.0 under reduce motion.
- **Close spring (0.3 s, damping 1).**
  - It matches Apple's smooth spring (bounce 0), and its length is in Material's Standard default spatial range (≈0.24 s).
  - It's faster than Apple's 0.5 s default, which suits an exit.
  - If a window is flicked closed, hand the finger's velocity to the spring and allow about 0.8 damping (Apple's momentum rule).
- **Opacity and colour.** Run these on a separate critically damped spring of about 0.1–0.2 s (Material's effects springs), not on the window's bouncy spring, so a window never flashes past full opacity.
- **Click sounds.** Keep them very short and soft (sine-like) and in one family, with a distinct sound for confirm vs cancel or back. Following Android's press/release split, a soft tick on touch-down and the action's confirm sound on release fits the touch model; a cancelled press plays no confirm. Rare events can be louder and longer.
- **Text size.** The HUD's `TextHold` rule (AGENTS.md), which keeps text at its laid-out size whatever the player's Roblox Text Size setting adds, departs from both Apple's at-least-200% and Android's 200% guidance. An in-game text-size option, laid out at 1.0×, 1.5× and 2.0×, would restore the intent while keeping control of the layout.
- **Targets.** Check that HUD buttons are at least 44 pt (iOS) and 48 dp (Android) in physical size on the smallest supported phone. Apple's absolute minimum is 28 pt.

### Gaps
- **Units.** How Roblox GUI pixels map to pt and dp on each phone wasn't researched. The HUD's test screens, such as 844×390, match iPhone point sizes, which suggests Roblox GUI units on iOS are roughly points; that's unverified.
- **Slop measurement.** How the HUD measures its 28 px slop (from the touch-down point or from the button's bounds) wasn't known to this research.
- **Haptics in Roblox.** Whether, and how, Roblox lets GUI code trigger phone haptics wasn't researched.

--!strict
-- Spec: wiki/systems/shark-movement.md (The ragdoll)
-- Your own shark on land as a ragdoll: its bodies, joints and muscles (SharkRagdoll) and how it flops (LandFlop).

return {
	-- The drawn shark's snout sits SNOUT_AHEAD of its length ahead of its physics Root's middle (SharkLooks), so the
	-- ragdoll is laid out under the Root so too.
	SNOUT_AHEAD = 0.5,
	-- The bodies: each piece of the shark's hull (SharkHull) is a convex mesh the engine collides by its real shape, at
	-- DENSITY, with GRIP of friction (FIN_GRIP on the pectoral fins, which slide on what they prop), elasticity 0. They
	-- weigh what their hulls hold: about 16 studs³ for the lemon shark as built.
	DENSITY = 1,
	GRIP = 0.5,
	FIN_GRIP = 0.3,
	-- The joints: ball sockets at the bones' heads. A spine joint bends up to SPINE_CONE_DEG any way and twists
	-- SPINE_TWIST_DEG either way; the neck NECK_CONE_DEG; a pectoral fin FIN_CONE_DEG, twisting FIN_TWIST_DEG.
	-- JOINT_FRICTION damps them: each joint's friction torque is this times the weight beyond it times its lever, so a
	-- swinging tail settles rather than wobbling on.
	SPINE_CONE_DEG = 32,
	SPINE_TWIST_DEG = 6,
	NECK_CONE_DEG = 22,
	FIN_CONE_DEG = 35,
	FIN_TWIST_DEG = 15,
	JOINT_FRICTION = 0.06,
	-- The muscles: limp (the user, 2026-11-14: "Make sure they actually look like they're flopping ragdoll-like on
	-- land ... instead of a ragdoll it looks like theyre still trying to swim"). Each joint's only pulls the body beyond
	-- it softly towards straight, MUSCLE times the weight beyond the joint times its lever, at MUSCLE_RESPONSE: under 1,
	-- it can't hold itself out, so lifted its ends hang, and it lies as it falls. A pectoral fin is held to its rest at
	-- FIN_STRENGTH, FIN_RESPONSE. Until 2026-11-14's second pass they were 2 to 4 and posed a curl and a whip each hop,
	-- with a sway lying still, which read as swimming.
	MUSCLE = 0.3,
	MUSCLE_RESPONSE = 12,
	FIN_STRENGTH = 0.8,
	FIN_RESPONSE = 12,
	-- Each hop (LandFlop): the body rises from the middle more than at its ends, HOP_ARCH more at HOP_MIDDLE of its
	-- length (from the snout) than it does on average; the chest rolls about its length by HOP_ROLL radians a second
	-- (half to all of it, either way) and turns by up to HOP_YAW; the head and the tail each spin up to HOP_FLAIL
	-- radians a second any way, the fins FIN_FLAIL. A jump flails JUMP_FLAIL times as much.
	HOP_ARCH = 1.3,
	HOP_MIDDLE = 0.42,
	HOP_ROLL = 6,
	HOP_YAW = 3.5,
	HOP_FLAIL = 9,
	FIN_FLAIL = 10,
	JUMP_FLAIL = 1.4,
	-- The ragdoll is built as the shark arrives, a piece every BUILD_GAP seconds.
	BUILD_GAP = 0.1,
	-- Leaving land, the drawn body goes from the ragdoll's pose to the swimming body's over BLEND_TIME seconds.
	BLEND_TIME = 0.25,
}

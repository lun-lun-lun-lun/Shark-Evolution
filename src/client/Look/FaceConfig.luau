--!strict
-- Spec: wiki/systems/animation.md (Faces)
-- The passive face's tunable numbers (SharkFace), named as in the page's Constants table. All proposed: tune them by
-- eye in Studio, then on phones.

local FaceConfig = {
	-- Faces move only on sharks at least this share of their distance from the camera long; further off they rest.
	MIN_APPARENT = 0.04,

	-- Blinks: every BLINK_EVERY seconds (shortest, longest), the lids shut for BLINK_HOLD seconds; DOUBLE_BLINK of
	-- them blink again DOUBLE_GAP seconds later. Lids snap shut and open: a lid stopped halfway pokes out of the eye.
	BLINK_EVERY = { 2, 6 },
	BLINK_HOLD = 0.12,
	DOUBLE_BLINK = 0.2,
	DOUBLE_GAP = 0.2,

	-- Looking: every LOOK_REFRESH seconds the eyes pick the nearest fish or shark within LOOK_RANGE body lengths (at
	-- least LOOK_RANGE_MIN studs), unless it's further behind the head than LOOK_FIELD (the cosine against its
	-- forward). With none, they glance round every GLANCE_EVERY seconds by up to GLANCE_SIZE of the iris's room,
	-- leaning ahead by GLANCE_AHEAD. The iris darts to a new gaze at SACCADE_RATE a second, and every MICRO_EVERY
	-- seconds it shifts by up to MICRO_SIZE of its room, so the catchlights shimmer.
	LOOK_REFRESH = 0.25,
	LOOK_RANGE = 8,
	LOOK_RANGE_MIN = 25,
	LOOK_FIELD = -0.3,
	GLANCE_EVERY = { 0.8, 2.5 },
	GLANCE_SIZE = 0.7,
	GLANCE_AHEAD = 0.35,
	SACCADE_RATE = 25,
	MICRO_EVERY = { 0.25, 0.7 },
	MICRO_SIZE = 0.12,

	-- What the shark is doing. Biting (one of BITE_MOVES playing) squints, the upper lids shut, with the brows in the
	-- angry V. Boosting focuses: the eyes fixed ahead and the brows FOCUS_BROW of the way to the V. In the air the eyes
	-- open wide and the brows rise to the happy arch, surprised. Brows and the wide-open lids ease at FACE_RATE a
	-- second; now and then (IDLE_BROW_EVERY seconds) an idle brow lifts by IDLE_BROW of the happy arch for a moment.
	BITE_MOVES = { "bite", "shake", "strike", "slingshot", "spin" },
	FOCUS_BROW = 0.6,
	FACE_RATE = 10,
	IDLE_BROW_EVERY = { 3, 8 },
	IDLE_BROW = 0.5,
	IDLE_BROW_HOLD = 0.6,
}

return FaceConfig

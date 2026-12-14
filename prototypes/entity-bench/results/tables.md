## Client frame (µs per frame, mean / p95)

| Swim | Shark | Way | Luau, native | Luau, interpreted | + BulkMoveTo, native | + BulkMoveTo, interpreted | Fish moved | Schools evaluated |
|---|---|---|---|---|---|---|---|---|
| start | M shark | current | 337 / 401 | 467 / 546 | 493 / 610 | 623 / 765 | 176 | 59.3 |
| start | M shark | optimized | 162 / 204 | 216 / 293 | 312 / 394 | 438 / 523 | 176 | 53.0 |
| start | M shark | optimized+lod | 111 / 141 | 143 / 179 | 219 / 303 | 290 / 378 | 96 | 26.7 |
| start | XL shark | current | 322 / 394 | 448 / 537 | 482 / 568 | 610 / 704 | 133 | 55.8 |
| start | XL shark | optimized | 138 / 179 | 176 / 229 | 297 / 370 | 348 / 427 | 133 | 49.1 |
| start | XL shark | optimized+lod | 92 / 122 | 132 / 179 | 202 / 289 | 239 / 306 | 69 | 24.3 |
| landmark | M shark | current | 267 / 332 | 379 / 450 | 361 / 425 | 480 / 587 | 80 | 50.1 |
| landmark | M shark | optimized | 90 / 112 | 131 / 166 | 193 / 261 | 225 / 304 | 80 | 42.6 |
| landmark | M shark | optimized+lod | 59 / 69 | 92 / 127 | 120 / 154 | 149 / 192 | 41 | 21.0 |
| landmark | XL shark | current | 275 / 321 | 388 / 458 | 370 / 456 | 490 / 613 | 71 | 48.9 |
| landmark | XL shark | optimized | 85 / 131 | 123 / 166 | 190 / 299 | 202 / 259 | 71 | 41.5 |
| landmark | XL shark | optimized+lod | 61 / 75 | 94 / 128 | 120 / 170 | 151 / 204 | 38 | 20.7 |
| open sea | M shark | current | 228 / 262 | 336 / 408 | 304 / 365 | 430 / 665 | 52 | 27.7 |
| open sea | M shark | optimized | 62 / 76 | 90 / 123 | 123 / 163 | 149 / 196 | 52 | 22.9 |
| open sea | M shark | optimized+lod | 44 / 56 | 64 / 80 | 81 / 117 | 96 / 128 | 26 | 11.1 |
| open sea | XL shark | current | 238 / 283 | 351 / 423 | 304 / 371 | 412 / 508 | 42 | 27.7 |
| open sea | XL shark | optimized | 54 / 64 | 80 / 115 | 113 / 163 | 132 / 169 | 42 | 22.0 |
| open sea | XL shark | optimized+lod | 41 / 54 | 60 / 73 | 75 / 111 | 94 / 124 | 21 | 11.2 |

## Tier-B step (µs per step, p50, the faster of two rounds; µs per fish)

| Fish | Schools | Layout | Native | Interpreted | µs per fish, native / interpreted | Neighbours | Rounds agree (native) |
|---|---|---|---|---|---|---|---|
| 300 | fleeing 20 sharks | soa | 331 | 584 | 1.10 / 1.95 | 1.6 | within 1% |
| 300 | fleeing 20 sharks | vec | 544 | 637 | 1.81 / 2.12 |  | within 6% |
| 300 | fleeing 20 sharks | aos | 501 | 616 | 1.67 / 2.05 |  | within 23% |
| 300 | fleeing 20 sharks | buf | 330 | 646 | 1.10 / 2.15 |  | within 1% |
| 1000 | fleeing 20 sharks | soa | 1072 | 2004 | 1.07 / 2.00 | 1.7 | within 9% |
| 1000 | fleeing 20 sharks | vec | 1735 | 2224 | 1.74 / 2.22 |  | within 9% |
| 1000 | fleeing 20 sharks | aos | 1841 | 2069 | 1.84 / 2.07 |  | within 1% |
| 1000 | fleeing 20 sharks | buf | 1065 | 2199 | 1.06 / 2.20 |  | within 4% |
| 2000 | fleeing 20 sharks | soa | 1988 | 3920 | 0.99 / 1.96 | 4.1 | within 1% |
| 2000 | fleeing 20 sharks | vec | 3328 | 4235 | 1.66 / 2.12 |  | within 3% |
| 2000 | fleeing 20 sharks | aos | 3566 | 4065 | 1.78 / 2.03 |  | within 10% |
| 2000 | fleeing 20 sharks | buf | 1778 | 4521 | 0.89 / 2.26 |  | within 14% |
| 4000 | fleeing 20 sharks | soa | 3832 | 7882 | 0.96 / 1.97 | 4.2 | within 2% |
| 4000 | fleeing 20 sharks | vec | 6852 | 8581 | 1.71 / 2.15 |  | within 2% |
| 4000 | fleeing 20 sharks | aos | 7308 | 8598 | 1.83 / 2.15 |  | within 3% |
| 4000 | fleeing 20 sharks | buf | 3781 | 8997 | 0.95 / 2.25 |  | within 3% |
| 300 | tight, still (worst case) | soa | 147 | 416 | 0.49 / 1.39 | 7.0 | within 0% |
| 300 | tight, still (worst case) | vec | 322 | 453 | 1.07 / 1.51 |  | within 4% |
| 300 | tight, still (worst case) | aos | 341 | 411 | 1.14 / 1.37 |  | within 2% |
| 300 | tight, still (worst case) | buf | 129 | 480 | 0.43 / 1.60 |  | within 1% |
| 1000 | tight, still (worst case) | soa | 526 | 1388 | 0.53 / 1.39 | 7.0 | within 2% |
| 1000 | tight, still (worst case) | vec | 1139 | 1514 | 1.14 / 1.51 |  | within 0% |
| 1000 | tight, still (worst case) | aos | 1181 | 1367 | 1.18 / 1.37 |  | within 3% |
| 1000 | tight, still (worst case) | buf | 494 | 1577 | 0.49 / 1.58 |  | within 1% |
| 2000 | tight, still (worst case) | soa | 1086 | 2876 | 0.54 / 1.44 | 7.0 | within 1% |
| 2000 | tight, still (worst case) | vec | 2383 | 3080 | 1.19 / 1.54 |  | within 1% |
| 2000 | tight, still (worst case) | aos | 2540 | 2794 | 1.27 / 1.40 |  | within 0% |
| 2000 | tight, still (worst case) | buf | 1058 | 3232 | 0.53 / 1.62 |  | within 1% |
| 4000 | tight, still (worst case) | soa | 2410 | 5848 | 0.60 / 1.46 | 7.0 | within 1% |
| 4000 | tight, still (worst case) | vec | 4850 | 6343 | 1.21 / 1.59 |  | within 0% |
| 4000 | tight, still (worst case) | aos | 4919 | 5823 | 1.23 / 1.46 |  | within 2% |
| 4000 | tight, still (worst case) | buf | 2226 | 6801 | 0.56 / 1.70 |  | within 1% |

## Predators (µs per step at 15 Hz, p50 / p95)

| Predators | Way | Native | Interpreted | µs per predator, native (mean) |
|---|---|---|---|---|
| 20 | rays | 17 / 81 | 22 / 89 | 1.42 |
| 20 | rays, staggered | 26 / 36 | 36 / 65 | 1.35 |
| 20 | field | 29 / 36 | 24 / 34 | 1.33 |
| 20 | decide | 15 / 21 | 12 / 17 | 0.80 |
| 100 | rays | 85 / 440 | 114 / 538 | 1.45 |
| 100 | rays, staggered | 139 / 219 | 169 / 263 | 1.48 |
| 100 | field | 91 / 103 | 118 / 191 | 0.91 |
| 100 | decide | 47 / 72 | 57 / 82 | 0.47 |
| 400 | rays | 353 / 1950 | 472 / 2329 | 1.47 |
| 400 | rays, staggered | 590 / 833 | 745 / 1096 | 1.50 |
| 400 | field | 360 / 428 | 484 / 704 | 0.92 |
| 400 | decide | 160 / 243 | 249 / 434 | 0.42 |
| 1000 | rays | 879 / 4959 | 1211 / 5991 | 1.51 |
| 1000 | rays, staggered | 1387 / 2106 | 1911 / 2863 | 1.42 |
| 1000 | field | 888 / 1064 | 1219 / 1681 | 0.91 |
| 1000 | decide | 407 / 578 | 639 / 1132 | 0.41 |

## Interest (µs per tick for 20 players, p50 / p95)

| Entities | Way | Native | Interpreted | Records a player a tick | Deferred | B/s a player at 10 Hz |
|---|---|---|---|---|---|---|
| 500 | naive | 85 / 99 | 441 / 653 | 50 | 0 | 5021 |
| 500 | cells | 113 / 125 | 291 / 420 | 65 | 2 | 6521 |
| 2000 | naive | 307 / 335 | 1511 / 1986 | 87 | 114 | 8669 |
| 2000 | cells | 355 / 468 | 747 / 1061 | 91 | 180 | 9144 |
| 5000 | naive | 758 / 851 | 3426 / 4276 | 95 | 401 | 9489 |
| 5000 | cells | 721 / 912 | 1739 / 2331 | 95 | 577 | 9500 |

## Engine moves (ns per part, p50 frame)

| Parts | Class | BulkMoveTo FireCFrameChanged | BulkMoveTo FireAllEvents | CFrame each | Building the CFrames |
|---|---|---|---|---|---|
| 450 | Part | 802 | 2436 | 2601 | 60 |
| 450 | MeshPart | 862 | 2643 | 2805 |  |
| 1000 | Part | 899 | 2663 | 2706 | 110 |
| 1000 | MeshPart | 931 | 2820 | 2851 |  |
| 2000 | Part | 1005 | 2719 | 2794 | 95 |
| 2000 | MeshPart | 1053 | 2809 | 2866 |  |
| 4000 | Part | 1099 | 2774 | 3124 | 101 |
| 4000 | MeshPart | 1115 | 3124 | 3082 |  |

## Single calls (ns)

| Call | Native | Interpreted |
|---|---|---|
| CFrame.fromMatrix(p, x, y) | 86 | 115 |
| CFrame.lookAt(p, q) | 104 | 138 |
| bit32 hash (CalmSchool.hash32) | 34 | 166 |
| math.sin | 13 | 31 |
| read 3 f32 from a buffer | 12 | 40 |
| read a Vector3 from an array | 22 | 39 |
| read t.p from a table per entity | 27 | 45 |
| read x, y, z from 3 number arrays | 14 | 37 |
| v * 2 + a (arithmetic) | 21 | 39 |
| v.Magnitude | 28 | 48 |
| v:Cross(a).X (method) | 52 | 53 |
| v:Dot(a) (method) | 62 | 50 |
| vector.cross(v, a).X | 13 | 37 |
| vector.dot(v, a) | 13 | 37 |
| vector.magnitude(v) | 13 | 40 |
| claim check: CalmSchool.fish (whole school of 32) | 6399 | 6324 |
| claim check: one fish alone | 180 | 361 |
| CalmSchool.evaluate, per fish (school of 32) | 197 | 199 |
| pool read Vector3 from a Luau array, before any parts (20,000 calls) | 8 | 26 |
| pool read Vector3 from a Luau array, before any parts (200,000 calls) | 8 | 27 |
| pool LocalTransparencyModifier 1, then 0 | 1099 | 1066 |
| pool Parent = nil when already nil | 78 | 77 |
| pool Parent = nil, then back | 15446 | 15111 |
| pool Size write | 2132 | 2253 |
| pool Transparency 1, then 0 | 1242 | 1187 |
| pool read CFrame | 91 | 113 |
| pool read Parent | 87 | 83 |
| pool read Position | 70 | 67 |
| pool read Vector3 from a Luau array | 8 | 25 |
| pool Clone + parent a part | 18685 | 17845 |
| pool Destroy a part | 5426 | 5173 |
| query GetPartBoundsInRadius 20 studs | 3996 | 5133 |
| query Raycast ahead 40 studs (wall check) | 1271 | 1524 |
| query Raycast down 2,000 studs (seabed) | 2799 | 3252 |
| query Spherecast ahead 40 studs, radius 3 | 1905 | 2250 |
| query height field sample (bilinear, Luau) | 44 | 135 |

claim check: one fish matches evaluate: {'studsApart': 0}

layout: {'bytes': 36960, 'schools': 880, 'fish': 5176}

height field error vs rays: {'bakeMs': 229.78619998320937, 'p95Studs': 20.47407036323159, 'p50Studs': 0, 'samples': 66049, 'maxStuds': 58.15189940169972, 'stepStuds': 12}

## Render, play mode (ms)

meshes loaded: 8 

| Variant | Fish | Frame p50 / p95 / p99 | Script p50 / p95 | Render CPU / GPU p50 | Draw calls | Triangles | Instances MB |
|---|---|---|---|---|---|---|---|
| empty | 0 | 4.15 / 5.19 / 5.58 | 0.01 / 0.01 | 0.00 / 0.00 | 4 | 40 | 101.8 |
| stand-in parts, moving | 450 | 4.13 / 4.91 / 5.61 | 0.57 / 0.68 | 0.00 / 0.00 | 4 | 4576 | 101.8 |
| stand-in parts, moving | 1000 | 4.89 / 5.89 / 6.41 | 1.35 / 1.78 | 0.00 / 0.00 | 4 | 10396 | 101.8 |
| stand-in parts, moving | 2000 | 6.31 / 7.34 / 7.70 | 2.58 / 2.99 | 0.00 / 0.00 | 4 | 21856 | 101.8 |
| 1 mesh, moving | 450 | 4.15 / 4.97 / 5.22 | 0.70 / 0.89 | 0.00 / 0.00 | 5 | 181480 | 101.9 |
| 1 mesh, moving | 1000 | 5.11 / 6.00 / 6.45 | 1.48 / 2.00 | 0.00 / 0.00 | 5 | 426280 | 101.8 |
| 1 mesh, moving | 2000 | 6.73 / 7.74 / 8.31 | 2.82 / 3.32 | 0.00 / 0.00 | 5 | 890920 | 101.8 |
| 1 mesh, moving | 4000 | 10.21 / 11.51 / 12.42 | 5.57 / 6.32 | 0.00 / 0.00 | 5 | 1789960 | 101.8 |
| 8 meshes, moving | 450 | 4.17 / 5.01 / 5.53 | 0.70 / 0.87 | 0.00 / 0.00 | 12 | 208920 | 101.8 |
| 8 meshes, moving | 2000 | 6.76 / 7.66 / 8.10 | 2.78 / 3.23 | 0.00 / 0.00 | 12 | 1011756 | 101.9 |
| 8 meshes, moving | 4000 | 10.21 / 11.50 / 12.29 | 5.42 / 6.08 | 0.00 / 0.00 | 12 | 2018148 | 101.9 |
| 8 meshes, still | 2000 | 4.13 / 5.26 / 5.84 | 0.00 / 0.00 | 0.00 / 0.00 | 12 | 998112 | 102.2 |
| 8 meshes, half moved a frame | 2000 | 5.32 / 6.22 / 6.73 | 1.60 / 1.97 | 0.00 / 0.00 | 12 | 1026408 | 101.9 |
| 8 meshes, still | 4000 | 4.11 / 5.30 / 5.72 | 0.00 / 0.00 | 0.00 / 0.00 | 12 | 2006472 | 102.1 |
| 8 meshes, half moved a frame | 4000 | 7.33 / 8.36 / 8.96 | 3.14 / 3.68 | 0.00 / 0.00 | 12 | 2063952 | 102.1 |

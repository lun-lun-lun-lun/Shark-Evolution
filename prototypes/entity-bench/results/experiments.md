
## client frame

- start, before the pass (four scans, no cache): p50 567 / 738; mean 615 / 780; fishMovedPerFrame 176 / 176; p95 890 / 1.08e+03; p99 1.11e+03 / 1.34e+03 (native / interpreted)
- start, shipped (grid, cache, distance updates, frustum): p50 135 / 177; mean 148 / 190; fishMovedPerFrame 37.4 / 37.4; p95 244 / 275; p99 294 / 354 (native / interpreted)
- start, shipped, distance updates off: p50 209 / 275; mean 216 / 282; fishMovedPerFrame 82.1 / 82.1; p95 340 / 435; p99 416 / 566 (native / interpreted)
- start, shipped, frustum skipping off: p50 196 / 241; mean 218 / 256; fishMovedPerFrame 76.4 / 76.4; p95 353 / 369; p99 447 / 418 (native / interpreted)
- start, shipped, both off: p50 374 / 434; mean 407 / 459; fishMovedPerFrame 181 / 181; p95 564 / 623; p99 732 / 768 (native / interpreted)
- landmark, before the pass (four scans, no cache): p50 380 / 505; mean 411 / 540; fishMovedPerFrame 79.5 / 79.5; p95 586 / 744; p99 727 / 949 (native / interpreted)
- landmark, shipped (grid, cache, distance updates, frustum): p50 82.7 / 117; mean 94.1 / 127; fishMovedPerFrame 16 / 16; p95 162 / 204; p99 255 / 270 (native / interpreted)
- landmark, shipped, distance updates off: p50 117 / 148; mean 131 / 161; fishMovedPerFrame 36.8 / 36.8; p95 216 / 242; p99 268 / 340 (native / interpreted)
- landmark, shipped, frustum skipping off: p50 121 / 153; mean 135 / 167; fishMovedPerFrame 33.5 / 33.5; p95 218 / 261; p99 285 / 340 (native / interpreted)
- landmark, shipped, both off: p50 189 / 225; mean 210 / 245; fishMovedPerFrame 83.6 / 83.6; p95 321 / 367; p99 387 / 470 (native / interpreted)
- open sea, before the pass (four scans, no cache): p50 332 / 438; mean 359 / 464; fishMovedPerFrame 52.1 / 52.1; p95 533 / 646; p99 587 / 741 (native / interpreted)
- open sea, shipped (grid, cache, distance updates, frustum): p50 60 / 82.6; mean 68.2 / 90.6; fishMovedPerFrame 8.41 / 8.41; p95 118 / 146; p99 180 / 179 (native / interpreted)
- open sea, shipped, distance updates off: p50 71.5 / 98.7; mean 80.7 / 112; fishMovedPerFrame 19 / 19; p95 136 / 174; p99 201 / 220 (native / interpreted)
- open sea, shipped, frustum skipping off: p50 81.7 / 108; mean 91.9 / 116; fishMovedPerFrame 22.6 / 22.6; p95 174 / 189; p99 256 / 259 (native / interpreted)
- open sea, shipped, both off: p50 120 / 159; mean 132 / 177; fishMovedPerFrame 54 / 54; p95 213 / 271; p99 251 / 392 (native / interpreted)

## update schedule

- every frame: staleFish 0 / 0; meanUsStart 393 / 438; errorPxP50 0 / 0; meanUsLandmark 201 / 313; fishMovedPerFrame 106 / 106; meanUsOpenSea 162 / 202; errorPxMax 0 / 0; errorPxP95 0 / 0 (native / interpreted)
- first tried: 2nd past 120, 4th past 200: staleFish 1.92e+04 / 1.92e+04; meanUsStart 299 / 374; errorPxP50 0.292 / 0.292; meanUsLandmark 165 / 200; fishMovedPerFrame 54.3 / 54.3; meanUsOpenSea 104 / 136; errorPxMax 3.84 / 3.84; errorPxP95 1.38 / 1.38 (native / interpreted)
- 2nd past 80, 4th past 160: staleFish 2.17e+04 / 2.17e+04; meanUsStart 270 / 331; errorPxP50 0.332 / 0.332; meanUsLandmark 152 / 200; fishMovedPerFrame 42.8 / 42.8; meanUsOpenSea 99.7 / 127; errorPxMax 3.84 / 3.84; errorPxP95 1.56 / 1.56 (native / interpreted)
- 3rd past 120, 6th past 200: staleFish 2.27e+04 / 2.27e+04; meanUsStart 268 / 317; errorPxP50 0.413 / 0.413; meanUsLandmark 139 / 182; fishMovedPerFrame 45.2 / 45.2; meanUsOpenSea 93.8 / 125; errorPxMax 6.39 / 6.39; errorPxP95 2.16 / 2.16 (native / interpreted)
- shipped: 2nd past 60, 3rd past 120: staleFish 2.15e+04 / 2.15e+04; meanUsStart 285 / 344; errorPxP50 0.28 / 0.28; meanUsLandmark 165 / 210; fishMovedPerFrame 44.2 / 44.2; meanUsOpenSea 98.7 / 143; errorPxMax 2.56 / 2.56; errorPxP95 1.23 / 1.23 (native / interpreted)
- 4th past 120, 8th past 200: staleFish 2.44e+04 / 2.44e+04; meanUsStart 246 / 283; errorPxP50 0.491 / 0.491; meanUsLandmark 138 / 169; fishMovedPerFrame 40.6 / 40.6; meanUsOpenSea 92.9 / 120; errorPxMax 8.93 / 8.93; errorPxP95 2.93 / 2.93 (native / interpreted)

## grid cell

- 50: landmark 20.7 / 31.2; open sea 22 / 31.7; candidatesPerFrame 218 / 218; start 27 / 35.4; entries 9.86e+03 / 9.86e+03 (native / interpreted)
- 100: landmark 17.9 / 28.4; open sea 17.7 / 26.7; candidatesPerFrame 221 / 221; start 21.3 / 30.5; entries 3.61e+03 / 3.61e+03 (native / interpreted)
- 200: landmark 16.7 / 24.5; open sea 16.8 / 23; candidatesPerFrame 226 / 226; start 18.9 / 28.3; entries 1.77e+03 / 1.77e+03 (native / interpreted)
- 400: landmark 18 / 25; open sea 17.4 / 24.1; candidatesPerFrame 233 / 233; start 22 / 29.3; entries 1.13e+03 / 1.13e+03 (native / interpreted)
- 800: landmark 20.5 / 27.1; open sea 16 / 22.3; candidatesPerFrame 262 / 262; start 25 / 32; entries 884 / 884 (native / interpreted)

## fish CFrame

- CFrame.lookAlong, then a yaw: nsPerFish 300 / 312 (native / interpreted)
- methods (before the pass): nsPerFish 211 / 263 (native / interpreted)
- no tail beat (far fish): nsPerFish 129 / 138 (native / interpreted)
- numbers, 12-number CFrame.new: nsPerFish 188 / 257 (native / interpreted)
- vector library (shipped): nsPerFish 145 / 204 (native / interpreted)

## CFrame on the heap

- CFrame on the heap: bytesEach 29.3 / 56 (native / interpreted)

## Vector3 on the heap

- Vector3 on the heap: bytesEach -36.7 / 0 (native / interpreted)

## BulkMoveTo batching

- 450, one call (shipped): nsPerPart 971 / 1e+03 (native / interpreted)
- 450, a call per 32 (a school): nsPerPart 964 / 995 (native / interpreted)
- 450, a call per 128: nsPerPart 961 / 959 (native / interpreted)
- 450, one call, all hidden (Transparency 1): nsPerPart 889 / 903 (native / interpreted)
- 2000, one call (shipped): nsPerPart 1.31e+03 / 1.45e+03 (native / interpreted)
- 2000, a call per 32 (a school): nsPerPart 1.28e+03 / 1.48e+03 (native / interpreted)
- 2000, a call per 128: nsPerPart 1.29e+03 / 1.45e+03 (native / interpreted)
- 2000, one call, all hidden (Transparency 1): nsPerPart 1.3e+03 / 1.25e+03 (native / interpreted)

## hide a pooled part

- Transparency 1, then 0 (shipped): nsPerHideAndShow 1.4e+03 / 1.36e+03 (native / interpreted)
- LocalTransparencyModifier 1, then 0: nsPerHideAndShow 1.16e+03 / 1.14e+03 (native / interpreted)
- parked far away and back, in BulkMoveTo: nsPerHideAndShow 2.11e+03 / 2.23e+03 (native / interpreted)
- Parent nil, then back (before the pass): nsPerHideAndShow 1.86e+04 / 1.82e+04 (native / interpreted)

## bones instead of parts

- Bone.Transform each: fish 450 / 450; nsPerFish 131 / 139 (native / interpreted)
- Bone.CFrame each: fish 450 / 450; nsPerFish 693 / 717 (native / interpreted)
- parts, one BulkMoveTo (shipped): fish 450 / 450; nsPerFish 917 / 916 (native / interpreted)

## tier-B variant

- 1000, planned: 3D 8-stud cells, cap 7: p50 569 / 1.38e+03; usPerFish 0.569 / 1.38 (native / interpreted)
- 1000, cap 4: p50 416 / 1.02e+03; usPerFish 0.416 / 1.02 (native / interpreted)
- 1000, cap 12: p50 819 / 1.95e+03; usPerFish 0.819 / 1.95 (native / interpreted)
- 1000, 16-stud cells (8 of them round): p50 557 / 1.41e+03; usPerFish 0.557 / 1.41 (native / interpreted)
- 1000, 2D columns, 8 studs: p50 370 / 965; usPerFish 0.37 / 0.965 (native / interpreted)
- 1000, dense counting-sort grid: p50 821 / 1.72e+03; usPerFish 0.821 / 1.72 (native / interpreted)
- 4000, planned: 3D 8-stud cells, cap 7: p50 2.51e+03 / 6.2e+03; usPerFish 0.627 / 1.55 (native / interpreted)
- 4000, cap 4: p50 1.9e+03 / 4.51e+03; usPerFish 0.476 / 1.13 (native / interpreted)
- 4000, cap 12: p50 3.48e+03 / 8.39e+03; usPerFish 0.871 / 2.1 (native / interpreted)
- 4000, 16-stud cells (8 of them round): p50 2.71e+03 / 6.71e+03; usPerFish 0.677 / 1.68 (native / interpreted)
- 4000, 2D columns, 8 studs: p50 1.79e+03 / 4.38e+03; usPerFish 0.448 / 1.1 (native / interpreted)
- 4000, dense counting-sort grid: p50 3.5e+03 / 7.31e+03; usPerFish 0.875 / 1.83 (native / interpreted)

## packets

- 500, per player, exact (built: naive): p50 87.5 / 408; p95 139 / 518; recordsPerPlayer 50.2 / 50.2 (native / interpreted)
- 500, per player, grid then exact, encoded per player: p50 159 / 328; p95 196 / 405; recordsPerPlayer 50.2 / 50.2 (native / interpreted)
- 500, shared 128-stud columns copied whole (wiki): p50 146 / 224; p95 205 / 297; recordsPerPlayer 65.2 / 65.2 (native / interpreted)
- 500, shared 64-stud columns copied whole: p50 219 / 356; p95 288 / 451; recordsPerPlayer 59.7 / 59.7 (native / interpreted)
- 500, shared records, exact per player (report's design 2): p50 138 / 267; p95 175 / 387; recordsPerPlayer 50.1 / 50.1 (native / interpreted)
- 2000, per player, exact (built: naive): p50 320 / 1.56e+03; p95 575 / 1.99e+03; recordsPerPlayer 86.7 / 86.7 (native / interpreted)
- 2000, per player, grid then exact, encoded per player: p50 517 / 1e+03; p95 669 / 1.42e+03; recordsPerPlayer 86.7 / 86.7 (native / interpreted)
- 2000, shared 128-stud columns copied whole (wiki): p50 374 / 788; p95 486 / 1.01e+03; recordsPerPlayer 91.5 / 91.5 (native / interpreted)
- 2000, shared 64-stud columns copied whole: p50 513 / 911; p95 812 / 1.14e+03; recordsPerPlayer 89.3 / 89.3 (native / interpreted)
- 2000, shared records, exact per player (report's design 2): p50 537 / 993; p95 784 / 1.31e+03; recordsPerPlayer 86.7 / 86.7 (native / interpreted)
- 5000, per player, exact (built: naive): p50 797 / 3.29e+03; p95 1e+03 / 3.66e+03; recordsPerPlayer 94.9 / 94.9 (native / interpreted)
- 5000, per player, grid then exact, encoded per player: p50 1.1e+03 / 1.79e+03; p95 1.68e+03 / 2.25e+03; recordsPerPlayer 94.9 / 94.9 (native / interpreted)
- 5000, shared 128-stud columns copied whole (wiki): p50 793 / 1.69e+03; p95 1.1e+03 / 2.22e+03; recordsPerPlayer 95 / 95 (native / interpreted)
- 5000, shared 64-stud columns copied whole: p50 987 / 1.93e+03; p95 1.49e+03 / 2.63e+03; recordsPerPlayer 95 / 95 (native / interpreted)
- 5000, shared records, exact per player (report's design 2): p50 1.22e+03 / 2.25e+03; p95 1.99e+03 / 2.7e+03; recordsPerPlayer 94.9 / 94.9 (native / interpreted)

## predator turn

- CFrame.fromAxisAngle (built): worstDegreesOff 0.028 / 0.028; nsPerTurn 293 / 320 (native / interpreted)
- in the plane, vector library: worstDegreesOff 0.0343 / 0.0343; nsPerTurn 74.3 / 129 (native / interpreted)
- normalised lerp (approximate): worstDegreesOff 5.49 / 5.49; nsPerTurn 56.1 / 107 (native / interpreted)

## sorting near schools

- 20: tableSortNs 226 / 235; insertionNs 677 / 2.39e+03 (native / interpreted)
- 60: tableSortNs 722 / 706; insertionNs 7.17e+03 / 2.03e+04 (native / interpreted)
- 150: tableSortNs 2.18e+03 / 2.19e+03; insertionNs 3.9e+04 / 1.14e+05 (native / interpreted)

## Play mode

- parallel, serial, main thread, 2000 fish: frame p50 8.17, p95 10.10, p99 10.66 ms; script p50 3.51 ms
- parallel, 1 worker, 2000 fish: frame p50 8.03, p95 10.09, p99 10.55 ms; script p50 0.00 ms
- parallel, 2 workers, 2000 fish: frame p50 8.12, p95 10.12, p99 10.53 ms; script p50 0.00 ms
- parallel, 4 workers, 2000 fish: frame p50 8.22, p95 9.61, p99 10.38 ms; script p50 0.00 ms
- parallel, 8 workers, 2000 fish: frame p50 8.39, p95 9.89, p99 10.57 ms; script p50 0.00 ms
- parallel, serial, main thread, 4000 fish: frame p50 12.27, p95 13.63, p99 14.32 ms; script p50 7.05 ms
- parallel, 1 worker, 4000 fish: frame p50 12.18, p95 13.66, p99 14.54 ms; script p50 0.00 ms
- parallel, 2 workers, 4000 fish: frame p50 12.50, p95 14.07, p99 14.98 ms; script p50 0.00 ms
- parallel, 4 workers, 4000 fish: frame p50 13.09, p95 14.79, p99 15.57 ms; script p50 0.00 ms
- parallel, 8 workers, 4000 fish: frame p50 13.70, p95 15.47, p99 16.04 ms; script p50 0.00 ms
- hidden, 0 hidden parts, 450 fish: frame p50 4.70, p95 5.78, p99 6.19 ms; script p50 0.81 ms
- hidden, 2000 hidden parts, 450 fish: frame p50 4.78, p95 5.77, p99 6.47 ms; script p50 0.81 ms
- hidden, 4000 hidden parts, 450 fish: frame p50 4.76, p95 6.24, p99 6.81 ms; script p50 0.81 ms
- shadows, CastShadow off, 2000 fish: frame p50 8.26, p95 9.71, p99 10.28 ms; script p50 3.70 ms
- shadows, CastShadow on, 2000 fish: frame p50 8.33, p95 9.89, p99 10.38 ms; script p50 3.73 ms

--!nocheck
-- Runs every Lune spec. From the repository root:
--
--   lune run tests/run.luau

local process = require("@lune/process")
local Harness = require("./Harness")

require("./SwimStep.spec")
require("./SpeedBudget.spec")
require("./BadNetwork.spec")
require("./SwimBody.spec")
require("./SwimBehaviour.spec")
require("./CalmSchool.spec")
require("./SchoolGrid.spec")
require("./Growth.spec")
require("./Bites.spec")
require("./Eating.spec")
require("./NetGuard.spec")
require("./Water.spec")
require("./OceanField.spec")
require("./Spring.spec")
require("./Rider.spec")
require("./Governor.spec")
require("./Quality.spec")
require("./Break.spec")
require("./PreyPick.spec")
require("./SpeedRings.spec")
require("./SharkHull.spec")
require("./LandFlop.spec")

process.exit(Harness.report())

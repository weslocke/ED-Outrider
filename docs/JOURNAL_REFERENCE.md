# What Outrider reads from the game, and the traps

The game writes a journal (`Journal.<date>T<time>.<part>.log`, one JSON object per line, UTC timestamps
to the second) plus a few companion files that it rewrites in place. This lists what Outrider uses and for
what, then the behaviour of the game that the code has to work around. Everything here was checked against
the code; the constants named are in `ed_outrider.py` unless another file is given.

## Line format

- The game writes `"event":"Name"` with no space after the colon. `Journals.read_file` only parses lines containing
  one of the `WANTED` byte strings, built from `_OTHER_EVENTS` and `outrider.commander.EVENTS` (plus
  `Fixed_Event_Life` and `POI_BYTES`, the FSS signals worth a detour), so **an event in neither is never seen**. The
  narrower sets (`MINED_EVENTS`, `SALE_DOCK_EVENTS`, `LOGIN_EVENTS`...) only route lines already let through: an event
  added to one must also be in `WANTED`.
  `outrider/unsold.py` has its own list (`INTERESTING`); `outrider/log.py` reads every line for the Log. The uploads
  (`outrider/uploads.py`) see every line of a live folder before this filter (`self.uploads.line(...)` in
  `read_file`), so EDDN, EDSM, Inara and EDDB2 get events Outrider itself never parses.
- Only complete lines are consumed (the game may be mid-write). Offsets are stored per file in
  `journal_files`; the same file seen in two folders (a copied legacy folder, two Proton prefixes) is read
  once (`twins`).
- A line missing a field the handler indexes is skipped with a message, not the whole file.

## Journal events used

| Events | What for |
|---|---|
| `FSDJump`, `CarrierJump`, `Location` | `Population` (`system_population`: no x5 bio bonus where people live). Visits, the jump path (`jumps`), current and previous position, region crossings. `FSDJump` `JumpDist`/`FuelUsed`/`FuelLevel` feed the fuel model (not when `BoostUsed`). `Taxi`/`Multicrew` mark rides that are not your ship's fuel or honk. A `Location` in the system you are already in is a relog, not an arrival (an older line, from a legacy folder read late, is judged against the arrival before it, not today's position). A session that starts docked (a login, a respawn) writes no `Docked`: its `Location` has `Docked: true` with `StationName`, `StationType`, `MarketID` and `StationServices`, and counts as the dock (the docked state, the hold's market for `CargoTransfer`). `FSDJump`/`CarrierJump`, and a `Location` that moves you (a respawn, a login elsewhere; not a relog), also move the Neutron Highway along its route (`highway_arrival`). A `Location`'s `OnFoot` (Odyssey: true on foot, the key left out aboard) sets or clears being on foot (`track_foot`, the Sessions' "On foot"), so a respawn decides it as a login does. `SystemSecurity`, `SystemFaction` and its `Factions[]` `MyReputation`: the overlay strip's and the Where I am tile's security and standing (`system_standing`, a populated system only; the colour by `SECURITY_KINDS`, from the symbol, as the words follow the game's language). Since 4.5 (Law & Disorder) `$GAlAXY_MAP_INFO_state_anarchy;` ("Un-policed", "Anarchy" before) is an unpopulated system's only, and a populated anarchy (`$government_Anarchy;`, now shown "Criminal") has `$GALAXY_MAP_SECURITY_low_criminal;`, `_medium_criminal;` or `_high_criminal;` (EDDN's traffic since 4.5, checked 2026-12-12; `SECURITY_WORDS`). |
| `Fileheader` | A game launch (its `part` 1; a later part continues the session): from it, or a `LoadGame`, until the session's `Location` the game is loading (meta `game_load`, `Journals.loading`) and the overlay shows nothing. Never counts as play (`LOGIN_EVENTS`). |
| `FSDTarget` | The targeted system (sound verdict, "leaving unfinished work" check) and its star class. `RemainingJumpsInRoute`: the route plotted in game's jumps left, this one included (1 for a lone target): the overlay's Target panel says "next jump of your route · N to go" above 1. |
| `StartJump` | Star class of the destination. `JumpType: Hyperspace` is written as the FSD starts charging, at the start of the countdown (before the game's own countdown call): the jump card and the speech queue clearing happen here, but the jump line's words wait for Status.json's FsdJump flag (bit 30, the tunnel: a "hyperspace" moment) or 8 s. |
| `Scan` | Bodies (`own_bodies`, the record used everywhere, and the line itself in `raw`: its orbit fields place the body for the suggested order, `outrider/orbits.py`, see Traps; rare stars and rare planet classes from `StarType`/`PlanetClass`; the green gas giant model from `PlanetClass`, `SurfaceTemperature` at full precision, `MassEM` and `Radius`: `outrider/ggg.py`), the arrival star's `WasDiscovered` (discovery streak verdict), first-scan `WasDiscovered`/`WasMapped`/`WasFootfalled` (`own_firsts`), landable `Materials` (jumponium), valuable finds. Nav-beacon scans (`ScanType` NavBeaconDetail/NavBeacon) never count as your discoveries. The arrival star can be scanned twice (the auto scan, then a Detailed one after the honk, or a nav beacon's): one arrival per visit. |
| `FSSDiscoveryScan` | The honk: `BodyCount`, `Progress`; triggers the arrival briefing. |
| `FSSAllBodiesFound` | All bodies found: the FSS debrief. |
| `FSSBodySignals` | Bio, geo and planetary mining location counts found by the FSS (spoken signal counts, bio finds), and a planetary anomaly (`$SAA_SignalType_PlanetAnomaly;`): the FSS names no Guardian or Thargoid site, so its line adds to what the DSS found, never replaces it (`own_signals.sites`, `SITE_SIGNALS`). In the FSS it is written about a second **before** the body's `Scan`, so the possible new codex entries its signals could be wait for that Scan (`fss_signals_pending`, then `codex_check`: a `codex_signals` moment); a body already scanned (an earlier visit, a nav beacon) is judged at once. |
| `SAASignalsFound` | DSS results: signal counts, `Genuses` (which genera are on the body), ring hotspots, and Guardian, Thargoid and "other" sites (named only once the DSS has mapped the body). Geology is a count only (`$SAA_SignalType_Geological;`): nothing names a body's geological features before the composition scanner's `CodexEntry`, so the features or sites left cannot be known (the surface map's Unscanned is bio only, see DESIGN_NOTES). |
| `SAAScanComplete` | A body mapped (`own_mapped`, the "mapped" call-out); for a ring, the only record that it was probed; for a body (not a ring) it also moves where the suggested order starts and adds the body to this visit's trail on the system map (`Journals.note_body_last`: `body_last`, `body_trail`). The DSS reaches only a body you are beside, and mapping from supercruise writes no `ApproachBody`. |
| `ScanBaryCentre` | A barycentre's orbit (`SemiMajorAxis`, `Eccentricity`, `OrbitalInclination`, `Periapsis`, `AscendingNode`, `MeanAnomaly`, `OrbitalPeriod`; `own_barycentres`): the schematic, and where the bodies round it are (`outrider/orbits.py`). Its parent is not in the line: it is the next entry after it in a child's `Parents` chain. |
| `ScanOrganic` | Sample runs: `Log` starts (and abandons any other run), `Sample`, `Analyse` completes. `Body` is the body id. It carries no position: a sample point is the live Status.json's within 90 s (`note_sample_point`), kept with the line's `Variant` (the variant's codex code, as a biology `CodexEntry`'s `Name`: `bio_spots.variant`). The game writes a biology `CodexEntry` in the same second just before a first `Log`: that is where you stand, not a plant. A run whose `Log` had no live reading (read in a catch-up, or before Outrider started) keeps the spots of its later samples (`run_spots`, review round 11 H). `Species_Localised` is the game's language: the run, and the species-complete line's value, are priced by the rules' English name from the `Species` code (`bio_names_en`; review round 11 D), the localised word only shown and said. |
| `CodexEntry` | Codex entries, "new to your codex", vouchers (one with no `BodyID`, a phenomenon in space, is no body's), a green gas giant confirmed: its entry is its type's `EntryID` + 1 (class I 1200501, green 1200502) and its `BodyID` is the main star's (4 of 4 in a capture of every player's EDDN traffic, 2026-10-25), and it is written **in the same second as the giant's own Scan** (4 of 4 in the same capture: the in-depth review of 2026-10-25; once the entry named a water-life giant over an ammonia-life one), so `outrider.ggg.match_green` finds the giant by that scan's time first (own_bodies first_ts, fss_ts: your first FSS scan's, kept when an AutoScan came before it and the mapping's rescan after; ts), else the entry's own body (an older journal), then by that class: the only giant of it, else the ones the model flags, else all of them (any giant when none has the class), "one of N" when several remain. A biology one (`Category` `$Codex_Category_Biology;`, `Name` `$Codex_Ent_<Genus>_<NN>_<variant>_Name;`, the species being `$Codex_Ent_<Genus>_<NN>_Name;`) is written each time the composition scanner reads a plant. Its `Name` is the variant's code, and the variant part is what sets the colour: the star class (`$Codex_Ent_Tussocks_01_F_Name;`) or a material (`$Codex_Ent_Bacterial_10_Polonium_Name;`), which `outrider.checklist.variant_colour` reads against the species' colour tables, so the colour is known in English whatever the game's language (kept as `bio_tags.variant`, and a ScanOrganic's `Variant` as `own_organic.variant`; the codex folders and the Exo-Biology checklist read it). The bark mound is "Bark Mounds" in the game and "Bark Mound" in the rules (its genus has the plural): `bio.species_by_name` knows both. It carries `Latitude`/`Longitude` on foot only (21 of the author's 23), so from the ship or SRV the position is Status.json's at that moment (`bio_tags`, BioScan's waypoints). A geology one (`SubCategory` `$Codex_SubCategory_Geology_and_Anomalies;`, `Category` Biology all the same) carried `Latitude`/`Longitude` in all 26 of the author's; kept in `geo_tags` (Status.json's when missing, as for a plant) so a screenshot can name the formation it shows. One is written per feature scanned (several per site, the same type more than once), so their number is not the geology signal count. A star or planet type (`$Codex_Category_StellarBodies;`) is logged once per region, the first time you scan one there: its `Name_Localised` is ambiguous for planets ("Terraformable", "Non Terraformable", "Standard gas giant" for many entries), so key on `EntryID` (`outrider/codex_bodies.py`); a planet's `BodyID` is not that planet's (usually the star you are near). Its "Ter" entries are the solid bodies with an atmosphere, thin ones too. The type is logged only the first time (109 of the author's 111 such lines say new), so a type you have scanned in a region counts as logged there even with no line in the journals kept; a nav beacon's read (`ScanType` `NavBeacon` or `NavBeaconDetail`, `NAV_BEACON_SCANS`) never does (review 2026-10-23 S6-B1: only NavBeaconDetail was left out). |
| `Screenshot` | F10 / Alt+F10 (HighRes) in the game: `Filename` `\ED_Pictures\Screenshot_0002.bmp` (or `HighResScreenShot_<date>_<time>.bmp`), `Width`, `Height`, `System`, `Body`, and from a ship on (or low over) a surface `Latitude`, `Longitude`, `Heading` (no `Altitude` seen); **on foot only the `Body`** (the author's three shots of a bacterium, 2026-10-25), so the position is the live Status.json's over that body within 90 s (`note_screenshot`, as `note_bio_tag`). The size is the render resolution, not the screen's (3072x1728 at a 2560x1440 screen with supersampling, a HighRes 4x: 12288x6912, 255 MB of BMP). The line is written ~2 s **before** the file exists (a HighRes one then takes a moment more to write), so the converter waits for the file and for its size to settle (`outrider.screenshots.wait_ready`). Names are reused once the folder is emptied: the line's time, not the name, tells two apart (`match_backlog`). Steam's F12 screenshots write no line. Live only (`note_screenshot`: never a catch-up or re-read, but a line under five minutes old, `SHUTDOWN_LIVE_S`, counts as live, so a re-read or a restart replays the latest ones; `State.shot_known` drops a shot converted, waiting or converting already). |
| `Disembark` | Footfall on a planet (`OnPlanet`). A live one (not `Taxi`, not `Multicrew`) waits for its suit line: the wrong-suit warning (round 10's S4, `Journals.suit_check`). |
| `DropshipDeploy` | A Frontline Solutions dropship drops you at a ground combat zone (`Body`, `BodyID`, `OnPlanet`). The ride is `BookDropship`, an `Embark` with `Taxi` at the station, then this line on the planet: **never a `Disembark`** (Kurbo26's journal, #23), so it is the step onto the ground: `track_foot` puts you on foot here as at a Disembark (kills there are the Sessions' "On foot"). Back aboard: an `Embark` (the dropship's retreat, with `Taxi`, or your own ship). |
| `SuitLoadout`, `SwitchSuitLoadout` | The suit you wear (`SuitName`: `explorationsuit_class*` is the Artemis, the only suit with a Genetic Sampler; `utilitysuit_*` the Maverick, `tacticalsuit_*` the Dominator, `flightsuit` the plain flight suit). `SuitLoadout` comes 2-10 s after every `Disembark` (S4); the CMDR tab's suit loadouts fold it too. |
| `ApproachSettlement` | `SystemAddress`, `BodyID`, `BodyName`, `Name`, `MarketID`, `StationServices`, `Latitude`/`Longitude`: a settlement approached on that body, live, quiets the wrong-suit warning for the visit (S4). Uploaded to EDDN and Inara on its own path. |
| `CommitCrime` | `CrimeType`, `Faction`, and `Bounty` or `Fine` (credits). A live one with a `Bounty` is the `wanted` moment, once per system stay and faction (round 10's S22); fines are not said. It names no system: where you are (`pos`). |
| `ApproachBody`, `LeaveBody`, `Touchdown` | Approach briefing, leaving a body mid-run, the body you are at (`body_here`), and where the suggested order starts plus this visit's trail (`note_body_last`; a `SupercruiseExit` or a `Location` at a planet or star does the same); your ship's landing spot. |
| `LaunchSRV`, `LaunchVessel`, `DockSRV`, `SRVDestroyed`, `SupercruiseExit`, `SupercruiseEntry`, `Liftoff` | Which body your SRV is out on and which SRV (`SRVType` `mev_rhino` is the Rhino); the ship marker; rigs lost with the Rhino. The Nomad launches with `LaunchVessel` (`VesselType` `lander01`, `VesselType_Localised` "Nomad") but docks with `DockSRV`, and Status.json reports it as an SRV (bit 26). `LaunchVessel` must keep the body you are on, as `LaunchSRV` does (PARSER_VERSION 37). |
| `MiningRefined` | 1 t of a commodity refined, by the ship's refinery (asteroids) or the SRV's: every one adds to the mined stock (meta `mined_stock`, `Journals.note_mined`); the SRV's alone are "Mined previously" (`own_mined`) and the Rhino's collections. Its `Type` is the symbol (`$painite_name;`), the market events' the plain id (`painite`): `outrider.cargo.cid` makes them one key. |
| `MultiSellExplorationData`, `SellExplorationData` | Cartographic sales (one row per page, keyed by file:offset), which systems were sold. They name no station or market: the sale's place is where you are docked (`sale_events`' station, market_id, station_type from meta `sale_dock`), its ship the latest `Loadout`'s `ShipID` (`Journals.ship_at`). `TotalEarnings` is what you were paid: `BaseValue` + `Bonus` less a hired NPC crew member's share (91 % of it on every page in the author's journals while one was hired, until `CrewFire`); `SellOrganicData`'s entries had no such cut (`outrider.earnings.crew_share`). |
| `SellOrganicData` | Vista Genomics sales, each `BioData` entry with `Species`, `Species_Localised`, `Value` and `Bonus` (credits; over 0 is the x5 check): what the entry paid is `Value` + `Bonus` (`sale_species`; My Samples' paid figure, S9-S5). A sale stored before PARSER_VERSION 53 kept no figures, only the species and whether a bonus was paid. `MarketID` is the market sold at (the station's name and type are the dock's). Two sales can share a second, so `bio_sales` rows are keyed by journal line (PARSER_VERSION 38); a visit sold in several goes (sales under 5 minutes apart) is one x5 check. |
| `Died`, `Resurrect` | Deaths and whether the ship (and its data) was lost: `Resurrect.Option` `recover` or `rejoin` (`SHIP_SURVIVED_OPTIONS`, `outrider/unsold.py`) means the ship survived (a death on foot or in the SRV puts you back in it), any other (`rebuy`...) that it was lost. A `Died` with no `Resurrect` before the next `LoadGame` counts as a loss (`SHIP_LOSS_SQL`; the mined stock's meta `mined_died`). Exobiology data is lost on any death, ship or not. A `Resurrect` (any `Option`) ends being on foot (`track_foot`): you are back in a ship, the recovered one or a rebuy; the `Location` written after it says otherwise when you respawn on foot (Odyssey's `OnFoot` true; the key is left out aboard), as it does at a login (review round 11 C: an on-foot death left the ship's later kills "On foot"). |
| `LoadGame`, `Commander`, `Rank`, `Progress`, `Promotion`, `Statistics`, `Shutdown` | Logins and sessions, credits at login, ranks, career statistics, the quit (recap, quit backup). `Commander` (`Name`) and `LoadGame` (`Commander`) both carry the `FID`, the commander's id: the commander filter (S9-S4, `[journals] commander`) takes a file's commander from the first of them within its first `FILE_CMDR_HEAD` bytes (`Journals.file_commander`), and every FID seen is kept (`cmdrs_seen`, meta `commanders_seen`). A continuation file (part 2 on: its `Fileheader` has `part` over 1) has no `Commander` line, so it takes its first part's (`outrider.uploads.continued_from`, the file before it in its folder). Written to Frontier's format; a real second commander's journals not yet seen. |
| `Loadout` | Ship, jump range, fuel capacity, unladen mass, FSD and Guardian booster, engineering modifiers, hull and core module health, rebuy, `HullValue`/`ModulesValue`. An Arx-bought ship's Loadout has `ModulesValue` but no `HullValue`, and its `Rebuy` covers the modules only, so the risk figures leave its rebuy out ("N× rebuy", the rebuy-multiple levels: `risk_rebuy`, page.js `riskRebuy`). Also the latest one per `ShipID` goes to `fleet_loadouts` (`note_fleet`, `fleet_figures` in `outrider/fsd.py`): the Highway's ship list and the exact plotter's inputs. A live Loadout's `On` per module (`loadout_modules`): a module listed on is no longer left off, and a critical one listed off (life support, FSD, thrusters, power distributor, sensors, fuel scoop, shields) is said once a login. |
| `EngineerCraft` | Engineering that moves the jump range before the next `Loadout`. |
| `Cargo` (`Vessel: Ship`) | Tonnes in the hold: the ship's mass for the fuel model. With `Inventory` (at login) the whole hold (`outrider.cargo.ship_snapshot`); otherwise only the count, the list being in Cargo.json. |
| `MarketBuy`, `MarketSell` | What you paid (`BuyPrice`; `MarketSell.AvgPricePaid` is the game's own average cost, 0 when unknown). At your carrier's `MarketID`, your own trades there (`cargo_events`). At a trade route's stop, its progress. `MarketSell` has `Type` (the plain lower-case id), `Count`, `SellPrice`, `TotalSale` and `MarketID`, no station name and nothing that says whether the tons were mined or bought: it counts as mining up to what the mined stock holds of it, min(`Count`, stock), its share of `TotalSale` (`mining_sales`; at your own carrier's market flagged `own_carrier`, your own money), the rest is trade. |
| `CargoTransfer` | `Transfers[]` of `Type`, `Count`, `Direction` (`tocarrier`, `toship`, `tosrv`). It names no carrier: it counts for yours only while docked at it (`Journals.cargo_dock`, replayed in order). A `tocarrier` transfer moves the mined part of its tons from the ship's mined stock to the carrier's (meta `mined_carrier`); `toship`, only while docked (`cargo_dock` set), moves up to what the carrier's holds back aboard, capped first at what the carrier held of it (its fold up to then: other players' purchases show only in your Market.json reads): ore stored on the carrier and sold later is still mined. `tosrv` never moves it, and a transfer between the ship and the SRV on a planet (the same event, `toship` / `tosrv`) moves nothing: the mined stock is the ship's and the SRV's together (`note_mined`). |
| `CarrierTradeOrder` | Your carrier's orders: `SaleOrder` n, `PurchaseOrder` n or `CancelTrade`, with `Price`; `BlackMarket` orders are left out. |
| `CarrierBankTransfer` | A deposit into (or withdrawal from) your carrier's bank: `CarrierID`, `Deposit` / `Withdraw`, `PlayerBalance`, `CarrierBalance` (the bank after). Its balance replaces the last `CarrierStats`' for the weeks of upkeep (the stats are written when the management panel opens, before a deposit); the reserve stays the stats'. |
| `CarrierDepositFuel` | Tritium from the **ship's** hold into the carrier's depot (`Amount`, `Total`: the depot after). Its `Amount` also comes off the mined stock's tritium (mined tons first, `note_mined`). |
| `CollectCargo`, `EjectCargo` | Cargo scooped or jettisoned (the ship's hold; no price). A live `CollectCargo` of a Guardian relic or a Thargoid item (`Type`, lowercase: `PICKUP_CARGO`: `ancientrelic`, `ancientorb`, `ancientcasket`, `ancienttablet`, `ancienttotem`, `ancienturn`, `ancientkey`; `unknownartifact` the Sensor, `unknownartifact2` the Probe, `unknownartifact3` the Link, `unknownbiologicalmatter`, `unknownresin`, `unknowntechnologysamples`, `unknownsack`, `unknownmineral`, `metaalloys`) on foot, in the SRV, landed or hovering under 1 km makes a pickup pin (`Journals.note_pickup_pin`: no line names the site itself; its position is Status.json's within 90 s). `EjectCargo` takes its tons off the mined stock. A death empties the stock only when it cost the ship (the hold is lost): at the `Resurrect` whose `Option` is not `recover` or `rejoin`, or at a `LoadGame` after a `Died` with no `Resurrect` (review 2026-10-23 S1-B5: a death on foot or in the SRV leaves the ship and its hold). |
| `FuelScoop`, `RefuelAll`, `RefuelPartial` | Last refuel. `FuelScoop` is written every 5 t scooped and again when the scoop ends (`Scooped` the tons since the last one, `Total` the tank after: the author's journals, 2026-10-25: 5.000518 t, then 2.96 t six seconds later), too seldom for a countdown, so the seconds to a full tank while scooping come from Status.json's `Fuel.FuelMain` over the last few seconds of readings with the scooping flag on (`ScoopWatch.to_full`). |
| `HullDamage`, `Repair`, `RepairAll`, `RepairDrone`, `AfmuRepairs`, `HeatDamage`, `HeatWarning`, `Interdicted`, `UnderAttack`, `CockpitBreached`, `JetConeBoost` | Hull and module health, danger alerts. A `Repair` lists what was repaired (`Items`; older lines `Item`): "Wear" is the ship's integrity, not the hull, so only "Hull" (or "All", or a `RepairAll`) sets the hull to 100 %. `JetConeBoost` is the FSD supercharge signal (neutron or white dwarf cone, `BoostValue` the multiplier): the next jump's range, the "supercharged" moment, and the Highway's auto-target trigger. **Tested in game, 2026-11-09:** nothing is written when a module is switched off or on. The AFMU switches its target off by itself (even one left on) and leaves it off, so an `AfmuRepairs` means "off until you act"; `Module_Localised` names it ("FSD (SCO)"). `Loadout` (login, respawn, docking, outfitting) is the only listing of `On`. Status.json: life support off sets bit 22 (in danger) at once and it clears 7-10 s after it is back on (three runs); shields off clears bit 3 with a `ShieldState` false at once, and both return only at half charge (about 3 min). The FSD, thrusters, distributor, sensors, fuel scoop, cargo hatch, docking computer and Supercruise Assist change no flag, even all off together, and `Pips` reads as usual. ModulesInfo.json has no on/off: `Power` is unchanged while a module is off (and is 0 for a power plant, canopy or cargo rack anyway); it is written on some panel opens only. **Heat:** 106% for 10 s and 127% for 38 s each wrote one `HeatWarning` and damaged a dozen modules (down to 70%) with no `HeatDamage` (none in 100 journals), so the damage shows only in the next `Loadout`; no file gives the heat percentage. So the heat alert fires on `HeatWarning` as well as `HeatDamage` (titled "Overheating", at most once per `HEAT_QUIET`, 30 s). A live `AfmuRepairs` starts the modules-left-off alert (`Journals.module_left_off`, `State.module_watch`). Live `UnderAttack` and `CockpitBreached` lines light the tablet Ship page's Under attack (out after `UNDER_ATTACK_QUIET_S`) and Canopy (latched until tapped). |
| `Docked`, `Undocked` | Docked state and services (`exploration` = Universal Cartographics, `vistagenomics`), dock/undock alerts. The sales' place too, followed line by line in meta `sale_dock` (journal-derived, replayed in order by a re-read; meta `docked` is kept through one), an Apex shuttle's dock included: you can sell your data where it took you. A `CarrierJump` while docked aboard that carrier (its `Docked`, the same `MarketID`) keeps the dock and moves its system: a ship stored at your carrier after it jumped is in its new system. |
| `CarrierBuy`, `CarrierDecommission`, `CarrierCancelDecommission` | A new carrier (`CarrierID`, `Callsign`, `Location`, `SystemAddress`: its state starts afresh), and giving one up (`ScrapRefund`, `ScrapTime` in epoch seconds; the scrapping writes nothing). Per Frontier's manual; not yet seen in a real journal. A `CarrierBuy` whose `CarrierType` is not `FleetCarrier` (a squadron leader buying the squadron's carrier) is not your own carrier. |
| `CarrierStats`, `CarrierLocation`, `CarrierJumpRequest`, `CarrierJumpCancelled` | Your fleet carrier. `CarrierStats` also gives its cargo total (`SpaceUsage.Cargo`: the cargo check), the capacity in use (`TotalCapacity - FreeSpace - CargoSpaceReserved`: a buy order's reserved space weighs nothing) and the depot (`FuelLevel`): the tritium's jumps. These, `CarrierJump` (keyed by its `MarketID`) and `CarrierDepositFuel` are kept in `cargo_events` for the carrier's measured jumps (S13 B). |
| `NavRouteClear` | The plotted route was cleared. |
| `NavRoute` | A route was plotted: NavRoute.json should follow, with the same timestamp. **The game does not always write it** (2026-10-14: three plots in a row left the file as the NavRouteClear before them wrote it; clearing and plotting a different destination wrote it again). Kept as meta `navroute_event` {ts, written}: an older NavRoute.json is not that route (`Journals.game_route`). |
| `FSSSignalDiscovered`, `SupercruiseDestinationDrop` | Notable stellar phenomena (`$Fixed_Event_Life_*`): the FSS lists a system's phenomena as identical lines in one second, so a kind keeps the most one listing had (`phenomena.n`, `NSP_BURST_S`); a drop names only the kind ("a ring phenomenon"), not which site, so each drop is one site visited (`phenomena_sites`). The honk never lists them: they come when the FSS is opened (0 of 5 listings in the honk's minute, the author's journals, 2026-11-10); a login inside such a system sometimes relists them by itself, just before `Location` (twice of three), and a relog keeps the visit's arrival time, so that relisting stays quiet once the visit was told (`Journals.nsp_told`). `FSSSignalDiscovered` also gives the signals worth a detour (`poi`, `poi_kind`): a Titan (`SignalType` `Titan`), Guardian beacons, generation ships, listening posts, number stations, tourist beacons, memorials; ordinary megaships are left out. Two listening posts in one system are both "Listening Post" in the game's words (`#index=` in `SignalName` tells them apart), and some are named ("Listening Post Pollux D568"). |
| `Materials`, `MaterialCollected`, `MaterialDiscarded`, `Synthesis`, `MaterialTrade`, `TechnologyBroker`, `ScientificResearch`, `MissionCompleted`, `EngineerContribution` | The materials inventory (`outrider.materials.apply`; each login's `Materials` is a full snapshot). `Synthesis` also teaches its recipe (`Name`, `Materials`: a list of `{Name, Count}`, in the oldest journals a `{name: count}` object), kept in the state's `recipes` (S15). Names seen: Limpet Basic, Fuel Basic and Repair Basic (the SRV's), Ammo Basic/Standard (multi-cannon), AX Remote Flak Ammo Basic. A live `MaterialCollected` whose `Name` starts `guardian_` or `ancient` (the obelisks' Pattern Alpha..Epsilon data) is a Guardian pickup, `tg_` or `unknown` (`unknownenergysource` is the Sensor Fragment, also `unknowncarapace`, `unknownenergycell`, `unknowntechnologycomponents`, `unknownorganiccircuitry`) a Thargoid one: on foot on a planet, in the SRV, landed (Status.json's flags) or hovering under 1 km (`PICKUP_PIN_HOVER_M`; Thargoid materials also drop in space after an AX fight, which makes none) it makes a pickup pin (`Journals.note_pickup_pin`). |
| `CrewHire`, `CrewFire`, `Statistics.Crew` | `outrider/unsold.py`: an NPC crew member's cut of payouts. |
| `StoredShips`, `ShipyardBuy`/`Sell`/`Swap`/`New`/`Transfer`, `SellShipOnRebuy`, `SetUserShipName`, `StoredModules`, `ShipLocker`, `SuitLoadout`, `CreateSuitLoadout` (and the loadouts' other changes), `EngineerProgress`, `Reputation`, `Powerplay*`, `Squadron*`, `Missions`, `MissionAccepted` and the missions' endings, `CargoDepot` | The CMDR tab (`outrider/commander.py`), checked against real journals on 2026-10-14. A `Missions` list's `Expires` is the seconds left, but a colonisation mission's is the time itself (a Unix time: `"Expires":1745159181`), its `Name` a `$...;` symbol with `Name_Localised`. Its `Complete` list (Frontier's manual: done, waiting to be handed in; no non-empty one in the author's journals yet, so unconfirmed) is still held and shown as done. `PowerplayRank` (0) comes just before `PowerplayJoin`, at the same second, and the join names only the power. `ShipLocker` lines carry the lists at login and at most changes during play, but some carry none (ShipLocker.json has them). `ShipyardSwap`'s `StoreOldShip` is the type in the journal's mixed case (`Explorer_NX`), `SellShipOnRebuy` writes `SellShipId`. Every `StoredShips` entry has `Hot`; no real `Loadout` has it (none was hot: Frontier's manual has it "if wanted at startup"). An `InTransit` entry names no destination or arrival time; the `ShipyardTransfer` before it does, and the fold keeps them (as for modules). A remote ship (`ShipsRemote`: `ShipMarketID`) and every stored module (`MarketID`) name only the system and the market of where they are, no station: the `stations` table (`Journals.note_station`, from `Docked`, a docked `Location` and these lists' own `MarketID` / `StationName`, PARSER_VERSION 69) names it, for the stations you have docked at (Discussion #17). A mining mission's `Name` starts `Mission_Mining` (any variant after it counts), its `Commodity` a `$Bertrandite_Name;` symbol beside `Commodity_Localised`: CMDR → Missions' 🔍 reads the symbol. Assumed from the journal's documented shape; none is in the author's journals yet, so unconfirmed. A Collect mission's `Name` is `Mission_Collect_RankEmp` (the author's 5, 2024-10; `Commodity` a symbol, `Count`), and its hand-in writes a `CargoDepot` `Deliver` (`ItemsDelivered`, `TotalItemsToDeliver`) before the `MissionCompleted`; an on-foot one starts `Mission_OnFoot_`. `Bounty`, `FactionKillBond`, `CapShipBond`, `RedeemVoucher` and `Died` also fold the vouchers held (meta `vouchers`), a `Bounty` a massacre mission's kills; `CommunityGoal`, `CommunityGoalReward` and `CommunityGoalDiscard` the goals joined (meta `community_goals`). See "Massacre missions, vouchers, Powerplay merits and Community Goals" below. |
| `ModuleStore`, `MassModuleStore`, `ModuleBuy`, `ModuleRetrieve`, `FetchRemoteModule`, `ModuleSellRemote` | The CMDR tab's stored modules between two `StoredModules` lists (`commander.modules_apply`), checked against real journals on 2026-10-14. `ModuleStore` names the module `StoredItem` (with `Hot` and its engineering; no `StorageSlot`, no value); `ModuleBuy` has `StoredItem` when the old module was stored rather than sold (`SellItem`); `ModuleRetrieve` has `RetrievedItem` and, when the slot held one, `SwapOutItem`, which is stored, except, it seems, a module that came free with the ship (twice in the author's journals: the line does not say so); `FetchRemoteModule` names the list's `StorageSlot` and the `TransferTime`, and its `ServerId` is not a market. A module in transit is listed with `InTransit` and no place or cost. The game writes `StoredModules` again a second or two after most of these. `ModuleSell` sells from the ship, not storage. `ModuleSellRemote` (`StorageSlot`) and `MassModuleStore` (`Items`) had no real line: Frontier's manual. |

## Companion files

- **Status.json** (read on mtime change, `read_status`): `Fuel.FuelMain`/`FuelReservoir`, `Flags`, `Flags2`,
  `BodyName`, `Latitude`, `Longitude`, `Altitude`, `PlanetRadius`, `Heading`, `Cargo`, `Destination`,
  `GuiFocus`, `FireGroup`, `SelectedWeapon` (the rail's Bio Scanner), `Pips`, `LegalState` and `Balance` (the
  tablet's Ship page: power distribution, a Wanted light unless `LEGAL_FINE` (Clean, Allied, Thargoid), the rebuy
  light), `timestamp`. Flags used: docked (bit 0,
  `FLAG_DOCKED`: the overlay hides the panels in `[overlay] hide_docked`, by default System, Target, Now and Bio),
  landed (1), supercruise (4, `FLAG_SUPERCRUISE`: the overlay's system panel shows only then), scooping (11), FSD
  charging (17), in your main ship (24, `FLAG_IN_MAIN_SHIP`: the overlay's Target panel shows only then, outside the galaxy map), in SRV
  (26), HUD analysis mode (27, `FLAG_HUD_ANALYSIS`: the overlay's analysis-only panels show only then), altitude from average radius (29), in the hyperspace tunnel (30, FsdJump: the jump line is said once it
  comes on after a hyperspace StartJump; auto honk waits while it is set; the overlay hides every panel); `GuiFocus`
  7-11 (system map, orrery, FSS, SAA, codex) hide the overlay too (`OVERLAY_HIDE_FOCUS`), 6 (the galaxy map) all but
  its Target panel and the alerts; `BodyName` with `Altitude` is the Target panel's near-body zone (the point ApproachBody is written); Flags2
  bit 0 on foot, bits 3/13/14 on foot in a station, hangar or social space (counted as docked), bit 4 on foot on a
  planet (`FLAG2_ON_FOOT_PLANET`) and bits 6/7 the suit's LowOxygen and LowHealth (`SUIT_LOW`: the suit warning,
  `suit_watch`, S9-S7, on their rise while bit 4 is set and none of the docked ones; bits 4, 6 and 7 are from Frontier's
  journal manual, not yet seen live). In the SRV, the
  Nomad or a fighter (bits 25, 26), `Fuel` and `Cargo` are the vehicle's, not the ship's: the fuel tile keeps the
  ship's last figures and shows the vehicle's separately. `outrider/chatter.py` (where chatter may talk),
  `outrider/rail.py` (the rail's lights) and `outrider/panel.py` (the Ship page's lights: shields up 3, silent running
  10, mass locked 16, FSD cooldown 18, overheating 20, in danger 22, being interdicted 23) read further flags;
  `State.module_watch` follows the in-danger flag (22) for life support left off (on at once, clear 7-10 s after it is
  back on).
- **NavRoute.json** (`read_navroute`): `Route[]` of `StarSystem`, `SystemAddress`, `StarPos`, `StarClass`; the
  route strip, star classes and "unreported" systems. An empty route means it was cleared, unless it is older than the
  journal's last `NavRoute` line: then the game has not written the new route (late, or never). The last hop is the
  system plotted to (`navroute_end`: auto-target's check for a waypoint beyond one jump).
- **Cargo.json** (`read_cargo_file`): the ship's whole hold (`Inventory[]` of `Name`, `Name_Localised`, `Count`,
  `Stolen`, `MissionID`), rewritten with every `Cargo` event (whose own line then has only the count). **Not
  always:** after `BuyDrones` the game wrote a count-only `Cargo` and left the file as it was (2026-10-19, 200 limpets
  bought, the file still empty), so limpets are moved by `BuyDrones` / `SellDrones` / `LaunchDrone` themselves, and a
  Limpet Basic `Synthesis` adds 4 (`SYNTH_LIMPETS`, `outrider/cargo.py`): after one the game writes only a count-only
  `Cargo` too (the author's journals, 2024-10-13: 4, then 8 after the next).
- **Market.json** (`read_market`): the market you last opened, with `MarketID`, `StationType` and `Items[]`
  (`Name` as `$platinum_name;`, `Name_Localised`, `BuyPrice`, `SellPrice`, `Stock`, `Demand`, `Category` as
  `$MARKET_category_metals;`). Only your own carrier's is kept (`carrier_markets`): the game overwrites the file at the next
  market. The categories of goods `outrider.cargo.CATEGORY_WORDS` lacks are learned from any market (meta `commodity_categories`).
- **Controls bindings** (`outrider/honk.py`): the active preset's `.binds` file in the game's Options/Bindings folder,
  for Primary Fire's keyboard binding and auto-target's (`GalaxyMapOpen`, `UI_Right`/`Left`/`Up`/`Down`, `UI_Select`,
  `UI_Back`, `CycleNextPanel`, and the galaxy map camera's `CamYaw*`, `CamZoom*`, `CamTranslate*`). `StartPreset.4.start` names a preset per line (General, Ship, SRV, On foot): the controls the
  game lists under General Controls (Interface Mode: the `UI_*`, `CycleNextPanel`, `CycleNextPage`; Galaxy Map: the
  `Cam*` camera; seen in Options > Controls, 2026-10-31) are read from the General one, the rest (`GalaxyMapOpen`, a
  ship mode switch) from Ship. Each control has `Primary` and `Secondary` slots; only a
  `Device="Keyboard"` slot whose `Modifier`s are all keyboard keys can be pressed.

## Traps and facts learned

**A body's orbit and where it is** (the navigation panel read in nine systems, 199 readings, 2026-11-07)
- `Scan` carries the orbit: `SemiMajorAxis` (metres), `Eccentricity`, `OrbitalInclination`, `Periapsis` (ω),
  `AscendingNode` (Ω), `MeanAnomaly` (degrees, at the scan's own `timestamp`), `OrbitalPeriod` (seconds) and `Parents`
  (nearest first: `{"Planet": 5}`, `{"Null": 3}` a barycentre, `{"Star": 0}`; the last is the root). A lone star with
  no orbit is the root. Journals from before about mid 2021 may lack `MeanAnomaly`.
- The game's orbits run the other way from the textbook: advance the mean anomaly from the scan's time by
  2π · elapsed / OrbitalPeriod, then negate it, before solving Kepler and turning by Ω, i and ω.
- A star's children (and a planet pair's) are in a frame turned by that parent's own Rz(Ω)·Rx(i)·Rz(ω), one level;
  a barycentre of stars turns nothing. The rest, and how far it holds: DESIGN_NOTES "Where the bodies are".
- **`DistanceFromArrivalLS` is no check of a position:** it is not the true distance once an angle is involved (up to
  6 ls off for moons the panel matched exactly), and for a planet of the root it is the orbit's radius, which any
  angle reproduces. Only the panel's readings check positions.

**Your fleet carrier's cargo** (checked in game with the author, 2026-10-07)
- Its Market.json lists only commodities with an order. A sell order shows `Stock` (the holding) and `BuyPrice` (what
  a visitor pays); a buy order shows `Stock` 0 and `Demand` (what it still wants), hiding what is aboard (silver:
  Stock 0, Demand 1, with 7 t there). Commodities with no order are not listed at all.
- The in-game Inventory screen at the carrier lists everything, but viewing it writes nothing.
- Opening the carrier's management or market writes `CarrierStats` just before Market.json.
- `CargoTransfer` names no carrier; `CarrierDepositFuel` takes from the ship's hold (moving tritium from the carrier
  to the depot is a transfer to the ship, then a deposit).
- Other players' trades with your carrier write nothing in your journal.
- A carrier jump burns `round(5 + ly × (25000 + used + depot) / 200000)` t (`used` = TotalCapacity - FreeSpace -
  CargoSpaceReserved, the cargo included; `depot` = FuelLevel before the jump): exact on 26 of the author's 27 recorded
  jumps. **Reserved space is not cargo:** a buy order holds space that weighs nothing. The 27 jumps all had none
  reserved; CarrierStats' own `JumpRangeCurr` (the jump the depot pays for in full) matches the formula on every line
  under 500 ly only with the reserved space left out (4,500 t reserved: 198.6 ly, not 180.7).
- `CarrierStats.Finance`: `CarrierBalance`, `ReserveBalance`, `AvailableBalance` (balance less reserve: can be
  negative, seen -1,051,595,783), `ReservePercent` (sometimes missing). No upkeep figure anywhere in the journal. The
  weekly upkeep comes out of the balance: on the author's carrier the balance fell 13,579,218 cr over a Thursday and the
  reserve stayed put.
- `CarrierStats.Crew`: one entry per role (`CrewRole`: Captain, Refuel, Repair, Rearm, Commodities, CarrierFuel,
  Exploration (Universal Cartographics), VistaGenomics, VoucherRedemption, BlackMarket, Shipyard, Outfitting,
  PioneerSupplies, Bartender); `Activated` false = not installed (no `Enabled`, no `CrewName`); `Activated` true with
  `Enabled` false = suspended. A suspended service is also left out of the next `Docked`'s `StationServices`.
  `CarrierCrewServices` (`CrewRole`, `Operation`: Activate, Deactivate, Pause, Resume, Replace) says a change between two
  CarrierStats; none in the author's journals yet.
- A carrier's jump in the journal (S13 B): `CarrierJumpRequest` (`SystemAddress`, `DepartureTime`), then at the
  departure time a `CarrierLocation` (only while the game runs; otherwise the next login's) and, only when you are
  aboard, a `CarrierJump` a minute later. `CarrierJump` has **no CarrierID** (its `MarketID` is the carrier's, with
  `StationType` FleetCarrier) and carries `StarPos`; `CarrierLocation` has none. Of the author's 248 requests, 172 have
  a CarrierJump. Timings (2026-12-12, the author's 248 bookings): the departure 15:10 to 18:14 after the booking
  mostly, up to 64 minutes in a busy system (`DepartureTime` already holds the delay); the 4 cancels 13-16 minutes
  before the departure; aboard, `CarrierJump` 60-63 s after it; the next booking never sooner than 296 s after the
  departure before (the cooldown). Nothing is written at the cancel cut-off, the lockdown or the cooldown's end.
  So Outrider clocks them from `DepartureTime` (page.js `carrierStage`): too late to cancel at T−10:00 and lockdown
  at T−3:20 (both the wiki's; the journals cannot confirm them), jumping for 60 s, the cooldown over at T+5:00 (296 s
  is the shortest seen: the "ready" line may come up to 4 s late).
  A carrier books one jump at a time: a new `CarrierJumpRequest` after the last one's departure, with no
  `CarrierJumpCancelled` between, means that jump was made even with no `CarrierLocation` or `CarrierJump` for it
  (`outrider.cargo.booking_made`, the Map's carrier path).
  A squadron's carrier writes `CarrierLocation` too (`CarrierType` SquadronCarrier, at every login).
  At a login (the author's journals, 2025-11 to 2026-10, checked 2026-10-30): `SquadronStartup`, then the squadron
  carrier's `CarrierLocation`, 0-17 s later (all 93 such logins), before or after `Location`: the order varies. Some
  logins have neither line though you are still a member (2026-07-01 and -04). So only a session with
  `SquadronStartup` and no carrier line by its `Shutdown` or the next `LoadGame` means the squadron has none
  (Journals.handle_squadron_carrier drops it then).
  Every `Carrier*` line names its `CarrierType` but `CarrierJump` (by `MarketID`, like `Docked` there: `StationType`
  FleetCarrier, the four-letter callsign as `StationName`) and `CarrierDepositFuel` (`CarrierID`, `Amount`, `Total`
  only). A member's journal has only the CarrierLocation lines. An officer's (Hiner399's as his squadron's leader,
  2026-11-01, issue #16; `tests/fixtures/squadron_carrier_officer.jsonl`) have the fleet carrier's shapes:
  `CarrierStats` (`TotalCapacity` 60000, `JumpRangeCurr`/`Max` 500, `DockingAccess` "squadron", Finance and Crew),
  `CarrierJumpRequest` / `CarrierJumpCancelled`, `CarrierCrewServices`, `CarrierTradeOrder`, `CarrierBankTransfer`; at
  a booking's departure a `CarrierLocation`, and aboard a `CarrierJump` about a minute later. Docked there:
  `LandingPads` 8 small, 8 medium, 16 large, and `squadronBank` among the services; the squadron bank itself writes
  nothing. Its tritium: two 17.5 ly jumps burned 7 t each (depot 1000, 5,074 t used) where the fleet carrier's
  formula says 8, so it is not estimated. Spansh calls a squadron carrier a "Drake-Class Carrier" too: its
  four-character callsign (`name`) tells it apart.
  The depot changes only by a jump and a `CarrierDepositFuel` (`Amount`, `Total` the depot after) or tritium donated by
  other players (not in your journal).

**Docking** (#3, 2026-10-14)
- `DockingGranted` has `LandingPad` (the number), `StationName`, `StationType`, `MarketID`; `DockingDenied` has `Reason`.
  Reasons in the author's journals: NoSpace 50, Distance 16, RestrictedAccess 4, TooLarge 2, Hostile 1 (Frontier's docs
  also list Offences, ActiveFighter, NoReason). A grant ends with `Docked`, `DockingCancelled` or `DockingTimeout`.
- The journal never says which layout a station uses (outposts, ports and Odyssey settlements come in several models), so
  there Outrider gives the pad number only. Starports (StationType Coriolis, Orbis, Ocellus or Bernal, AsteroidBase,
  Dodec) and carriers have one layout each (#12, after the LandingPad plugin); a squadron carrier is a FleetCarrier with a
  four-letter name, a colonisation ship a SurfaceStation (or unknown) with one of seven MarketIDs.
- The docking computer taking over writes `Music` with `MusicTrack` "DockingComputer", 2 to 10 s after DockingGranted
  in the author's journals; its module is `int_dockingcomputer_advanced` (or `_standard`) in the Loadout. `Music` is
  in `LOGIN_EVENTS` too: the main menu's track is written at every launch before `LoadGame`, so it never counts as play.
- `SendText` (your own chat) carries `To`, `Message`, `Sent`: Outrider reads only the LandingPad plugin's test
  commands from it ("!sppad 34").

**Status.json**
- It is rewritten only when something in it changes. A player standing still (a stopped Rhino included)
  produces no new reading, so "fresh" means "the game is live and this is the latest reading", not "written
  in the last second". Positions are paired with journal events only within 90 s of the event.
- With two live folders a stale Status.json in the other one must not replace the newer reading (compare
  `timestamp`).
- `Destination` appears only for navigation targets locked from the ship. A planetary mining location shows as
  `Name: "$SAA_Unknown_Signal:#type=$PlanetaryMiningLocation_Name;:#index=3;"` (`MINING_LOCATION_RE`), with
  `System` and `Body`. Targets selected from an SRV (a rig, a deposit) write nothing at all.
- The on-foot-in-station bits come from the documented flags and have not been confirmed in a live file.
- `GuiFocus` values auto-target relies on: 0 the cockpit (no panel), 6 the galaxy map (the full list is
  `outrider.target.GUI_FOCUS`). `Destination.System` is the targeted system's id64 (the check that auto-target worked); when the galaxy map plots a route of several jumps it is the first hop, and NavRoute.json's last hop is the system chosen, which auto-target also accepts.
  Flags auto-target's guards read: docked (bit 0), landed (1), FSD charging (17), in danger (22), being interdicted
  (23), in SRV (26), in the hyperspace tunnel (30); Flags2 bit 0 on foot.
- **Status.json's `GuiFocus` can lag the galaxy map by many seconds, or not come at all; the journal's `Music` does
  not** (a recording of every Status.json change beside the journal, 2026-10-23). Opened right after a supercharge, the
  map's `Music` `GalaxyMap` came within a second while `GuiFocus` stayed 0 for over 4 s; **Target System closes the map
  by itself** (`FSDTarget`, then `Music` `Supercruise` a second later) while `GuiFocus` stayed 6 for 18 s, the new
  `Destination` written meanwhile. Auto-target takes the Music since its run began as the map's word (`Targeter.focus`,
  `State.music_now` reading the live journal's end), and **`FSDTarget`, written the moment Target System takes**, as
  the sign the map is about to close by itself (`State.fsd_target_now`); a Music track change while the map stays
  open says nothing, so only the Music after the key that closes the map counts as its closing.
- **In danger (bit 22) is set on every jump**, no threat needed: on from the FSD charge (5-7 s before StartJump) until
  some 16-26 s after the FSDJump, any star class, nothing near (logged in game 2026-10-09: 16, 16 and 26 s). The
  same on entering supercruise (lifting off a planet: on until 16 s after the SupercruiseEntry). A guard
  on it refuses everything in those seconds; Target next waits it out (`State.arrival_danger_until`, up to
  `AUTOTARGET_DANGER_WAIT` after the arrival).

**Mining and the Rhino**
- `MiningRefined` is 1 t and names neither body nor position. The body comes from the SRV state (per game
  session, `track_srv`); the position must come from Status.json at that moment. Ship-based ring mining writes
  it too: left out of the bodies' records (no SRV out), counted in the mined stock (mining income).
- Nothing in a sale says whether its tons were mined: the mined stock (refined, minus moved to your carrier,
  deposited in the carrier's depot, ejected or lost in a death that cost the ship) decides, so ore bought and sold with mined ore of the same kind is trade for the part over it.
- **Ring mining**: a `SupercruiseExit` (or a login's `Location`) with `BodyType: PlanetaryRing`
  opens a stint. `ProspectedAsteroid` has `Materials[{Name, Proportion}]`, `Content` (engineering materials, not the
  commodity), `Remaining` (under 100: already mined) and `MotherlodeMaterial`, **no position**; `AsteroidCracked` and
  `LaunchDrone` (`Type` Prospector / Collection) fill it. **No journal line names the hotspot**: only a live Status.json
  `Destination` does (`$SAA_RingHotspot:#type=$Alexandrite_name;;`, `Body` = the ring's BodyID; `RING_HOTSPOT`; its
  `Name_Localised` is the words, "Alexandrite Hotspot", which `State.destination` shows instead of the symbol), so a
  hotspot is a ring and a mineral (five of one mineral in a ring cannot be told apart). Status.json in a ring has no
  Latitude / Longitude / Altitude. The SRV's `MiningRefined` stays out of a ring's stint.
- **Cores**: `AsteroidCracked` has only the ring's `Body`: no mineral, no id; nothing is written for the scanner, the
  fissures or the charges. The minerals only cores give (`outrider.mining.CORE_ONLY`) are never in a
  `ProspectedAsteroid`'s `Materials`, only its `MotherlodeMaterial`. In the author's journals (2023-05 to 2025-11): 47
  found, 41 cracked, 12 to 19 t each (15.6 on average), all refined within about 7 minutes of the crack, a ton at a time.
- The game logs nothing when a Rhino mining rig is placed, fills, is picked up (empty or full), is placed again or is
  targeted (preparing one only opens a panel: `GuiFocus` 2). Checked live on 2026-11-15, game 4.4.2.1 (Status.json
  only shows the cargo scoop opening during a pickup), and again on 2026-12-12, game 4.5.0.0 (build r337337: two rigs,
  one full and one at 8 of 12, one picked up and placed again): still nothing, and no new event name anywhere in that
  build's journals. Outrider therefore marks rigs with the co-pilot button (`State.mark_rig`). Frontier often adds
  journal events some weeks after a feature ships, but two versions have now gone by without them: look again after
  the next game update, then route them into `mark_rig` and the pickup path and make the button optional.
- Collecting from a rig writes one `MiningRefined` per ton (plus an SRV `Cargo`, and some raw-material
  `MaterialCollected` lines such as nickel, manganese, niobium and sulphur, which go to the materials inventory like
  any other) at a fixed spot right over the
  rig. One rig can give several collections; an empty rig gives nothing. Rig numbers are the lowest free slot
  1-6 and a collection leaves the rig deployed.
- A rig lands about 7 m behind the cockpit along the heading (`RIG_BEHIND_M`, from SrvSurvey; a replayed run
  put the collection within 0.3 m of that point). Pickup range is under 5 m (`RIG_TAP_M`).
- The game allowed two rigs about 44-51 m apart and draws a 50 m ring (`RIG_SPACING` default 50).
- Leash: a community guide ("Rhino Planetary Mining", CMDR Dunn Actual) found a warning at 4 km and the rig
  destroyed at 5 km (`RIG_LOST_M`). Outrider warns earlier by default (`rig_warn` 3.5 km, again at 4.5 km).
- A rig refills in about 5.5-8 minutes (same guide), hence "probably full" after 8 (`RIG_FULL_S`).
- `LoadGame` inside an SRV names the ship, but inside the Nomad its `Ship` is `Lander01` (`Ship_Localised` "Nomad"), which
  is not a ship of yours (`not_a_ship`); `Location` only says `InSRV`. The SRV type is carried over from the
  last `LaunchSRV` that was never docked. While an SRV deploys from the ship's bay, Status.json is written for some
  seconds without the in-SRV flag: never take that for "back in the ship" (only InMainShip, bit 24, a minute on).
- `Liftoff` fires for every hop between sample sites and when the ship is dismissed with you on foot; use
  `LeaveBody` for "left the body".

**Selling**
- Universal Cartographics sells 50 systems per page and writes one `MultiSellExplorationData` per page. Pages
  of one "sell all" came 7 to 67 s apart in one player's journals, so the "data still aboard" line waits 90 s
  after the last page (`SALE_QUIET_S`). Several pages can share a second, so sale rows are keyed by the
  journal file and byte offset.
- Vista Genomics pays x5 when nobody had set foot on the body; the `WasFootfalled` of your first scan decides
  (a rescan after your own landing says footfalled). A sale can sell some species and keep others aboard.

**Discovery flags**
- `WasDiscovered`, `WasMapped` and `WasFootfalled` are kept from your *first* scan of a body: after you sell,
  a rescan says "discovered". Older journals lack `WasFootfalled`; treat it as unknown, not false,
  until a later scan of the body says false (a later true may be you, so it stays unknown).

**Spansh and EDSM**
- Spansh stamps bodies uploaded through EDDN with the journal's own event time. Your own upload therefore looks
  like an update at the moment of your scan; the firsts watch allows `FIRSTS_OWN_GRACE` (120 s) for that.
- Spansh's body search cannot filter on planetary mining locations, and Spansh stores only the mining
  location count, not what a location holds or where it is. Search for them in the Local database.
- Bodies last reported by a pre-Odyssey client (before `LEGACY_CUTOFF`, 2022-11-29) have no signals block and
  thin-atmosphere worlds marked not landable: shown as "old data", never added to values.
- A system Spansh lists may still 404 on its dump for a while (`NO_DUMP_RETRY`).
- A body's signal counts in Spansh's dump (`signals.signals`) are keyed by the journal's own symbols
  (`$SAA_SignalType_Guardian;`, `$SAA_SignalType_Thargoid;`, `$SAA_SignalType_PlanetAnomaly;`...), so `SITE_SIGNALS`
  reads them as it reads `SAASignalsFound` (`spansh_sites`, S9-S3: "reported by others" until your own DSS counts
  them).
- `needs_permit` is on Spansh's system records (the id64 search, `Spansh.permit_ids`), not its station records. It is
  set on systems such as Shinrarta Dezhra, a common home, so the permit check leaves out the system a route is plotted
  from (`route_permits`, bug check #30).

**Fuel and the frame shift drive**
- Fuel per jump = `MaxFuelPerJump` x (distance / range at this mass) ^ p. `FSD_POWER` (`outrider/fsd.py`) holds p per drive size
  (size 2 = 2.00 ... size 8 = 2.90, standard and SCO alike); the Caspian's Mk II SCO drive
  (`FSD_POWER_ITEM`, `outrider/fsd.py`) is 2.5025. Guardian boosters add `GUARDIAN_BOOST` (`outrider/fsd.py`) light years. Sources: EDCD
  coriolis-data (`frame_shift_drive.json` "fuelpower", `guardian_fsd_booster.json` "jumpboost") and
  EDDiscovery's EliteDangerousCore (`ModuleList.cs` "PowerConstant", which rounds the Mk II to 2.503).
- The Caspian's **SCO Mk II** drive (`int_hyperdrive_overcharge_size8_class5_overchargebooster_mkii`): fuel multiplier
  0.011 (coriolis-data; Auto_Neutron's table says 0.004), power 2.5025, a neutron supercharge of ×6 (every other
  drive ×4), 6.8 t MaxFuelPerJump. Checked against the author's real Loadout: FSDOptimalMass 7238.5 (engineered),
  MaxFuelPerJump 6.8 and a size 5 Guardian booster (10.5 ly) give 82.97 ly, the Loadout's own `MaxJumpRange` and the
  game's. `fleet_figures` still checks every drive's figures against `MaxJumpRange` (within 1%) and, when they miss,
  plots with the optimal mass that range implies.
- `JetConeBoost` says a supercharge happened, not where: the Highway takes it as "boosted in this route system" only
  when you are at a route system (`maybe_autotarget`), and only within `HIGHWAY_LIVE_S` of the line.
- `Loadout` is only written at login and at outfitting, so an `EngineerCraft` in between is applied by hand (the
  fuel model does; `fleet_loadouts` rows stay as of their Loadout).
  Jet-cone boosts wear modules but health only updates at the next `Loadout`.

**Uploads** (EDDN, EDSM, Inara and EDDB2: `outrider/uploads.py`, `outrider/eddn.py`, `outrider/inara.py`,
`outrider/eddb2.py`)
- Logged in docked, `Location` names the station as its `Body` (`BodyType` "Station"): the session takes a body from
  it only when it is a planet or a star (or the line has no `BodyType`), as EDMC does.
- `Docked` names no body. A station on a planet's surface (`eddn.PLANETARY_STATIONS`) gets the body you approached as
  EDDN's `Body`/`BodyType`, as EDMC adds it.
- `ScanOrganic` has no position. EDDN's `Latitude`/`Longitude` come from a live Status.json on that body read 90 s
  before to 10 s after the scan (`ORGANIC_SYNC_S`), else are left out. `Analyse` is never sent: it can be written in
  another system.
- Crew in another commander's ship is told by `JoinACrew`'s `Captain` not being the commander: nothing is uploaded
  then.
- `horizons` / `odyssey` come from `LoadGame` only: a key it leaves out stays out.
- The game version (`gameversion`, from the file's `Fileheader` or `LoadGame`) says which galaxy a session is in: a
  3.x one is the Legacy galaxy, whose data nobody takes (EDSM answers 208, Inara does not take it, and EDDN's live
  schemas leave it out), so nothing of it is sent (`Session.legacy`, `blocked()` "legacy"); "alpha" or "beta" in it, or a
  `JournalBeta.` / `JournalAlpha.` file name (`SOURCE_RE`), is the beta, never sent either. Nothing is sent before a
  version is known ("version"). A backfill's Preview says how many lines each left out (S7-S6: "412 lines left out,
  the Legacy game (3.8)").
- Market.json, Outfitting.json, Shipyard.json, FCMaterials.json and NavRoute.json are sent only when their timestamp is
  from 5 s before the event's to `FILE_LATE_S` (30 s) after it and their `MarketID` is the event's (`_wait_check`): NFS
  can serve an older file, and the game can write the file well after its line (a fleet carrier's first market of a
  docking, 2026-10-11: no commodity went with the old 5 s window). A live wait ends after `FILE_WAIT_S` and says so.
- EDDB2 gets the position lines, `Loadout`, `NavRoute` and `NavRouteClear` as the game wrote them (less the ship's names,
  unless shared). NavRoute.json is matched within 10 s of its line (`ROUTE_WINDOW_S`); after 30 s (`ROUTE_WAIT_S`) the line
  goes without a route, and the file is still looked for up to 300 s (`ROUTE_LATE_S`): found, the line goes again with it.
- Inara: a login's start-up lines (ranks, inventory, the ship...) end with the ship's `Cargo`, which sends them as one
  batch. A login docked (`Location` with `Docked`) or a ship swap may be followed by a `Docked` that is no new
  docking, and docking again where you undocked without leaving is none either; a hyperspace jump can start from
  normal space (off a carrier) with no `SupercruiseEntry`. The game writes `SuitLoadout` at every disembark and
  `CommunityGoal` often while you are signed up, so each goes only when it changed.

**Massacre missions, vouchers, Powerplay merits and Community Goals** (the author's journals, 2024-10 to 2026-07,
checked 2026-11-06 for round 10's S8, S9, S15 and S19)
- Massacre missions: only three, none finished. `Name` `Mission_Massacre_Conflict_War` (two, abandoned within four
  minutes) and `Mission_MassacreWing_Legal_Military` (held three days, abandoned); `TargetFaction`, `KillCount`,
  `DestinationSystem` (the target system), `Wing`, and for pirates `TargetType` `$MissionUtil_FactionTag_Pirate;`. No
  kill of a target faction was made while one was held and none was redirected (the six `MissionRedirected` lines are
  assassinations and a salvage), so **the counting rule could not be checked against them**: Outrider uses the
  community's (a kill counts for one mission per giving faction, its oldest unfinished first; the kill in the target
  system) and words the figure "counted"; the game's `MissionRedirected` overrides it ("✓ done"). A kill in a conflict
  zone or of a Thargoid writes a `FactionKillBond` and no `Bounty`, so a bond counts as a `Bounty` does (review round 11
  I: "Mission_Massacre_Conflict_War" read "0/30 counted" whatever was killed; until then bonds were left out); a
  `Bounty` and a bond for one target at the same second count once, should the game write both for one kill
  (`kill_line`), and the target faction is compared by `commander.faction_key` (a Thargoid one may be a symbol). What the lines do show: a `Bounty`'s `VictimFaction` is the same plain text as a mission's `TargetFaction`
  (all 52 Bounty lines plain names, none `$...;` or localised; three assassination kills matched their missions' target
  faction), and an assassination's `MissionRedirected` is written at the same second as its kill's `Bounty`.
- `Bounty`: `Rewards[]` `{Faction, Reward}` (one kill can pay two factions), `TotalReward`, `VictimFaction`, `Target`,
  `PilotName`. `FactionKillBond`: `Reward`, `AwardingFaction`, `VictimFaction` (all 139 of the author's are Powerplay
  conflict zones: `AwardingFaction` a power, "Nakato Kaine"). A Thargoid kill's names the Pilots' Federation by its
  symbol, `"AwardingFaction":"$faction_PilotsFederation;"` (with `_Localised`), the victim `"$faction_Thargoid;"`;
  its redemption says `"Faction":"PilotsFederation"`. The vouchers are held by the bare name
  (`commander.faction_name`) and a redemption pays the faction whose `faction_key` (letters and digits, lower case)
  is its own, so either spelling pays them; the tile shows the game's words (review round 11 E: the bonds stayed held
  under the raw symbol).
- `RedeemVoucher`: `Type` `bounty` (6), `CombatBond` (10), `codex` (4); no `BrokerPercentage` on any (that is on
  `PayFines` / `PayBounties`: `25.0` when paid through Interstellar Factors). A bounty redemption has `Amount` and
  `Factions[]` `{Faction, Amount}` (Amount their sum); each faction's amount was what it owed, or that ×1.2 (a bonus:
  288,880 earned, 346,656 paid). A **blank `Faction` ("")** stands for a faction it does not name: each of the three
  matched a held faction's amount (×1 or ×1.2), and every one of the six redemptions paid everything held, so a blank
  clears the rest (`commander.vouchers_apply`). A combat-bond redemption names one `Faction` a line, followed by a
  second line with `Amount` 0, and in the author's Powerplay redemptions a "PilotsFederation" line pays a bonus nothing
  was earned for (after Thargoid kills it pays their bonds). Bonds redeemed were
  91 to 96 % of the `FactionKillBond`s summed since the last redemption or death (unexplained: the line shows the
  bonds held as earned).
- `Died` loses every voucher: the next redemption after each of the author's deaths paid only what was earned after it.
- `Docked`'s `StationServices` names Interstellar Factors `facilitator` (196 of 1,228 Docked lines), the voucher office
  `voucherredemption`; `StationFaction` is `{Name, FactionState}` (`FleetCarrier` at a carrier). Redemptions paid
  factions other than the station's (at a station controlled by a third faction), so the controlling faction is only
  one place your vouchers are surely taken.
- `PowerplayMerits`: `Power`, `MeritsGained`, `TotalMerits` (335 lines). No line marks Powerplay's weekly cycle (none of
  the Powerplay lines says anything about one): its end, Thursday 07:00 UTC, is a constant (`commander.PP_CYCLE_TICK`).
- `CommunityGoal`: `CurrentGoals[]` of `{CGID, Title, SystemName, MarketName, Expiry, IsComplete, CurrentTotal,
  PlayerContribution, NumContributors, TopTier {Name: "Tier 5", Bonus}, TopRankSize, PlayerInTopRank,
  PlayerPercentileBand}`, with `TierReached` ("Tier 2") and `Bonus` once a tier is reached (missing in 575 of 2,089).
  Every goal you have joined, one or two at a time; never an empty list (no line at all without one). Written within two
  minutes of the login in 73 of the 78 journals that have one (it is in `LOGIN_SNAPSHOTS`: not play), then every few
  minutes whatever you do (1,593 lines). A goal joined is listed seconds after its `CommunityGoalJoin` (`CGID`, `Name`,
  `System`); a finished one stays listed (`IsComplete` true) for days past its `Expiry`; after a
  `CommunityGoalReward` (`CGID`, `Reward`) the next list leaves it out. No `CommunityGoalDiscard` in the author's
  journals (Frontier's manual: `CGID`).

**Suits, settlements, crimes and mining stints** (the author's journals, 2023-05 to 2026-07, 262 files, read only, checked
2026-11-06 for round 10's S4, S21 and S22)
- **Disembark and SuitLoadout:** 1,732 `Disembark`, 1,732 `SuitLoadout`, 1,732 `Embark`, 1 `SwitchSuitLoadout`. The
  `SuitLoadout` comes **after** its `Disembark`, never before: 1,722 directly after one, 2-10 s later (2 s 328 times,
  3 s 991, 4 s 338, 5-10 s 65, once 36 s); the other 10 after a login's `Location` (on foot at the login), a `Liftoff`
  and three snapshots. 1,729 of the 1,732 disembarks have their suit line within the next 40 lines; none had one in
  the 10 s before. Hence `SUIT_PAIR_S` 45 and a pairing that takes either order. `Embark` writes no suit line.
- **Disembark's flags:** `OnPlanet` 1,713, `SRV` true 1,676 (out of the SRV, not the ship), `OnStation` 6, `Taxi` 0,
  `Multicrew` 0. A disembark with neither (`OnPlanet` and `OnStation` false, `Body` the star) was at a fleet carrier.
- **Suit names:** `explorationsuit_class1` 1,730 times, `flightsuit` 4 (at stations and a carrier, never on a
  planet). No Maverick or Dominator in these journals, so the warning's wording of them is from Frontier's names, and
  no real line has made it fire. `SuitName_Localised` is the game language's ("Artemis Suit"): the page's words come
  from the symbol (`SUIT_WORDS`).
- **ApproachSettlement:** 111 lines, every one with `SystemAddress`, `BodyID` and `BodyName` (and `Latitude` /
  `Longitude`); construction sites too ("Planetary Construction Site: ..."). Its `StationServices` lists
  Interstellar Factors as `facilitator`.
- **On-foot missions:** none in these journals (`Mission_OnFoot_...` never appears; the accepted ones are Courier
  152, AltruismCredits 17, Collect 5, PassengerBulk 3, Massacre 3, Delivery 2, Assassinate 1). The rule matches the
  `Name` symbol, which the login's `Missions` list carries too (`Mission_Courier_War_name`): rows kept before the
  `on_foot` flag get it at the next login, without a re-read.
- **CommitCrime:** 17 lines, each `{CrimeType, Faction, Fine}` (14) or `{CrimeType, Faction, Bounty}` (3), never both,
  never a system. The bounties: `dockingMajorTresspass` and `dockingMajorBlockingLandingPad` (500 cr each), each
  20-30 s after the same faction's `Minor` fine; the police attacked at once (`UnderAttack`, `HullDamage`). One came at
  the same second as a `DockingDenied` with `Reason` `Hostile` ("Criminals have no docking privileges": a bounty can
  make a station hostile, so that refusal names the nearest Interstellar Factors while one is on you, batch 9); no
  `Offences` refusal is in these journals (`Reason` counts: NoSpace 50, Distance 16, RestrictedAccess 4, TooLarge 2,
  Hostile 1). Fines: blocking a pad, dumping near a station, dumping dangerous cargo, firing or colliding in a no-fire
  zone, reckless weapons discharge.
- **Mining stints and where they end:** 48 ring stints with refining, in 23 system stays (45 to 541 t a stay, one ring
  each). 22 ended with a hyperspace jump straight out of the ring (`StartJump` then `FSDJump`, no `SupercruiseEntry`:
  19 then docked after a drop the journal marks `BodyType` `Star`, a carrier's, 3 jumped on), 20 with a
  `SupercruiseEntry` (17 then docked in the same system: 7 after a `Star` drop, 6 at a `Planet` drop, 4 at a
  `Station`; 3 hopped to another ring), 6 at the end of a session. So the recap (S21) is made at `FSDJump`
  (read before the jump moves `pos`: the system mined in) and at `Docked`; a `StartJump` is no leaving (7 of 3,661
  hyperspace `StartJump`s were followed by another `StartJump`, 2 by a `Shutdown`).
- **Replayed** (every journal through `Journals.handle` on an in-memory database, each line taken as live, 2026-11-06):
  47 mining recaps (a stay with several docks gets one per dock, each counting from the last), the 3
  `wanted` moments, no `wrong_suit` (every disembark in the Artemis), no line skipped.

**Other**
- `Shutdown` is written only on a clean quit; a crash writes nothing, so the last event is where a session
  ended. It also leaves Status.json saying live with the dead session's flags, and the relaunched game does not
  rewrite it until the new session is in (hence `game_load`: the overlay waits for the `Location`). A clean quit can
  leave it saying live too (no new file after the `Shutdown`): a reading at or before the last `Shutdown` is never live
  (`read_status`, meta commander `shutdown_ts`, kept across restarts).
- `CarrierLocation` is written at login and at a booked jump's departure, but only while the game runs; a
  booked jump is assumed done 300 s after departure until confirmed (`CARRIER_SETTLE`).
- `HullDamage` also reports fighters (`PlayerPilot` false or `Fighter` true) and the SRV or Nomad you drive, whose
  lines carry no `Fighter` key at all (every ship line in the author's journals has `"Fighter": false`), and `HeatDamage` can repeat every few
  seconds (one alert per 30 s).
- A replay (re-read, legacy import, catch-up after a restart) delivers old events; anything spoken or
  position-based must check `live_event(ts)`. Every moment is checked once more where the page gets them
  (`State.moment_live` in `moments_summary`): a journal share back after a drop, or a sync tool behind, delivers old
  lines while the page is awake (complete review 2026-10-30).

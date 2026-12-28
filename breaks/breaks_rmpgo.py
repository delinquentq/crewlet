"""What the dashboard reads of a removal, the row on the retention report, and the broker's one route: each broken once."""
F, A = "dashboard/src/contract/fleet.ts", "dashboard/src/contract/alarms.ts"
API, LOG, CMD, ENG = "./internal/api/", "./internal/statelog/", "./cmd/crewlet/", "./internal/engine/"
KNOWS, WAITS, ALARM = "TestTheDashboardKnowsHowFarANodesRemovalIs", "TestTheDashboardWaitsPastANodesRemoval", "TestTheDashboardKnowsTheAlarmItActsOn"
LIVE, ROW, ONCE, VOTER = ("TestTheLiveColumnReadsNoOnlyOfANodeThatIsGone", "TestANodeThatIsOnlyAwaySaysSoOnItsRow", "TestTheReportListsPresenceOnce",
                          "TestABrokerRemovalConfirmsAndNamesEachRefusal")
R, B = "cmd/crewlet/retention.go", "internal/api/fleetbroker.go"
BREAKS = [
  ("a step has no words", F, '"leaving", "out", "returning"] as const;', '"out", "returning"] as const;', API, KNOWS),
  ("what others are still given has another name", F, "  copies: number;\n", "  streams: number;\n", API, KNOWS),
  ("a loss is asked for by another name", F, 'REMOVAL_LOSSES = ["without_roles", "without_copies"]', 'REMOVAL_LOSSES = ["without_roles", "without_data"]', API, KNOWS),
  ("a loss is left out", F, 'REMOVAL_LOSSES = ["without_roles", "without_copies"]', 'REMOVAL_LOSSES = ["without_copies"]', API, KNOWS),
  ("how much that is has another name", F, "  bytes: number;\n  /** What to know beforehand", "  size: number;\n  /** What to know beforehand", API, KNOWS),
  ("the dialog gives up before the engine does", F, "NODE_REMOVAL_TIMEOUT_MS = 30_000;", "NODE_REMOVAL_TIMEOUT_MS = 20_000;", API, WAITS),
  ("a node's file is said by another kind", A, '= "fleet_setting_not_set";', '= "fleet_setting_unset";', LOG, ALARM),
  ("one whose removal goes on is removed", R, "	case n.Removal == coord.RemovalOut:\n", '	case n.Removal != "":\n', CMD, LIVE),
  ("one that was removed is stopped", R, "	case n.Removal == coord.RemovalOut:\n", "	case n.Removal == coord.RemovalOut && false:\n", CMD, LIVE),
  ("the report leaves it out", "internal/statelog/report.go", "Live: live[id], Removal: in.Removals[id]}", "Live: live[id]}", LOG, ROW),
  ("the report isn't told of it", "internal/engine/retentionreport.go", "			in.Removals[removal.Node] = removal.Step\n", "			_ = removal\n", ENG, ONCE),
  ("a node's id is taken for a voter's", B, "	if !raftpeer.Valid(peer) {\n", "	if !raftpeer.Valid(peer) && len(peer) != len(\"node-c\") {\n", API, VOTER),
  ("a voter goes without its id repeated", B, 'if peer == "" || r.URL.Query().Get("confirm") != peer {', 'if peer == "" {', API, VOTER),
  ("force is lost", B, "engine.BrokerRemoval{Peer: peer, Force: force, By: actor}", "engine.BrokerRemoval{Peer: peer, By: actor}", API, VOTER),
  ("it is always forced", B, "engine.BrokerRemoval{Peer: peer, Force: force, By: actor}", "engine.BrokerRemoval{Peer: peer, Force: true, By: actor}", API, VOTER),
  ("nobody asked for it", B, "engine.BrokerRemoval{Peer: peer, Force: force, By: actor}", "engine.BrokerRemoval{Peer: peer, Force: force}", API, VOTER),
]

"""The page of a node's removal: each part broken once, in the dashboard's source."""
D, S = "dashboard/src/", "dashboard/src/routes/settings/"
WORDS, PAGE, BROKER = "src/lib/nodeRemoval.test.ts", "src/routes/settings/NodeRemoval.test.tsx", "src/routes/settings/FleetBroker.test.tsx"
FLEET, NODE, GESTURE, GATE = ("src/routes/settings/FleetSettings.test.tsx", "src/routes/settings/NodeSettingsReview.test.tsx",
  "src/routes/settings/RetentionGesture.test.tsx", "src/routes/settings/GateDialog.test.tsx")
STEPS, LEFT, COMES = "every step the engine can say has words", "says what is left of it, and what it waits for", "a check says what others are given"
LOOKED, REFUSED, LOST, LESS, PAGES, PANEL = ("is looked at by the engine first, and asked for once", "that the engine refuses says why, and is forced only",
  "that nobody answered may be under way", "that is under way can be told to wait for less", "says what becomes of the page", "is asked for from the broker's panel too")
BACK, CAN, FAR, LISTED, READ = ("is asked first, says what starts it", "is offered only what can be done with it", "says how far it is over the rest of its page",
  "is listed as removed and nowhere else", "is read every two seconds while it goes on by itself")
MAYBE, OPENS, WAY = "may have been made where nobody answered", "a removed node opens its page", "an eviction says where a node that won't come back is removed"
TYPED, WHOLE, ALONE, PEER = ("a voter is taken out only once its id is typed", "a dead member's button asks for its node's removal",
  "a voter whose node now runs as a leaf leaves the group alone", "removing a voter nobody can name types its peer id")
N, F = S + "NodeRemoval.tsx", S + "Fleet.tsx"
BREAKS = [
  # The words.
  ("one that is out is under way", D + "lib/nodeRemoval.ts", "=> !isRemoved(r) && !comesBack(r);", "=> !comesBack(r);", WORDS, STEPS),
  ("one that comes back is under way", D + "lib/nodeRemoval.ts", "=> !isRemoved(r) && !comesBack(r);", "=> !isRemoved(r);", WORDS, STEPS),
  ("one on its way down can be started", D + "lib/nodeRemoval.ts", 'new Set<Step>(["stopping", "leaving", OUT])', "new Set<Step>([OUT])", WORDS, STEPS),
  ("one that nobody removed stays down", D + "lib/nodeRemoval.ts", "r !== undefined && DOWN.has(r.step)", "r === undefined || DOWN.has(r.step)", WORDS, STEPS),
  ("a step has no words", D + "lib/nodeRemoval.ts", 'return "It’s down, and the others are told to count on it no more.";', 'return "";', WORDS, STEPS),
  ("one with nothing left to give gives no copies", D + "lib/nodeRemoval.ts", "return r.copies > 0\n", "return r.copies >= 0\n", WORDS, LEFT),
  ("one that ends its work finishes it", D + "lib/nodeRemoval.ts", 'return r.now ? "It ends', 'return !r.now ? "It ends', WORDS, LEFT),
  ("what it waits for is left out", D + "lib/nodeRemoval.ts", "[howFar(r), r.waits && `It waits: ${r.waits}.`]", "[howFar(r)]", WORDS, LEFT),
  ("one that is down finishes its work", D + "lib/nodeRemoval.ts", "  if (!runs) return", "  if (!runs && bytes < 0) return", WORDS, COMES),
  ("one with nothing to give is said to give some", D + "lib/nodeRemoval.ts", "  if (removal.copies === 0) return", "  if (removal.copies < 0) return", WORDS, COMES),
  ("work is waited for that isn't", D + "lib/nodeRemoval.ts", 'now ? "ends the work it runs" : "finishes its work"', '"finishes its work"', WORDS, COMES),
  # Asking for it.
  ("the check removes it", N, '      dry_run: how.check ? "true" : undefined,\n', "", PAGE, LOOKED),
  ("its warnings are left out", N, "for (const text of checked?.warnings ?? []) {", "for (const text of [] as string[]) {", PAGE, LOOKED),
  ("it isn't hurried", N, '      now: how.now ? "true" : undefined,\n', "", PAGE, LOOKED),
  ("it can be asked for while the engine looks", N, 'held: "The engine is looking at what that comes to.",', "held: undefined,", PAGE, LOOKED),
  ("nobody hears that it is taken", N, "      title: `${node} is ${removalWord(said.removal)}`,\n", '      title: "",\n', PAGE, LOOKED),
  ("the fleet isn't read again", N, "      message: removalSentence(said.removal),\n    });\n    onTold();\n", "      message: removalSentence(said.removal),\n    });\n", PAGE, LOOKED),
  ("forcing is offered after every refusal", N, "force || why?.forceable ||", "force || why ||", PAGE, REFUSED),
  ("forcing is never offered", N, "force || why?.forceable ||", "force ||", PAGE, REFUSED),
  ("it is forced without another look", N, '    how: force ? "force" : "",\n', '    how: "",\n', PAGE, REFUSED),
  ("one that is refused can be asked for", N, 'held: "It can’t be removed like this." }', "held: undefined }", PAGE, REFUSED),
  ("why it is refused is kept back", N, "      {why && <OrderRefusal refused={why} />}\n", "", PAGE, REFUSED),
  ("a check that nobody answered may be under way", N, 'refusedBy(err, tried ? LOST : "")', "refusedBy(err, LOST)", PAGE, LOST),
  ("nobody hears that it may be under way", N, 'refusedBy(err, tried ? LOST : "")', 'refusedBy(err, "")', PAGE, LOST),
  ("it is asked for with nothing new", N, 'held: more ? undefined : "Nothing would change.",', "held: undefined,", PAGE, LESS),
  ("it can be told nothing new", N, 'held: more ? undefined : "Nothing would change.",', 'held: "Nothing would change.",', PAGE, LESS),
  ("one that ends its work is asked to", N, "  if (live && !going?.now) {\n", "  if (live) {\n", PAGE, LESS),
  ("one that waits for nobody can be forced", N, "(going?.waits && !going.force)", "(going && !going.force)", PAGE, LESS),
  ("one that is forced can be forced", N, "(going?.waits && !going.force)", "going?.waits", PAGE, LESS),
  ("every node serves this page", N, "  if (live && node === answer.this_node) {\n", "  if (live) {\n", PAGE, PAGES),
  ("none serves this page", N, "  if (live && node === answer.this_node) {\n", '  if (live && node === "") {\n', PAGE, PAGES),
  ("the work of one that is down is waited for", N, "  if (live && !going?.now) {\n", "  if (!going?.now) {\n", PAGE, PAGES),
  ("the broker's panel leads nowhere", F, "            onRemove={setRemoving}\n", "            onRemove={() => {}}\n", PAGE, PANEL),
  # Having it back.
  ("its engine is said to be started for it", N, "    : away && startsNow(away)\n", "    : answer\n", PAGE, BACK),
  ("its engine is said to be started by hand", N, "    : away && startsNow(away)\n", "    : false\n", PAGE, BACK),
  ("why it can't be had is kept back", N, "      {refused && <OrderRefusal refused={refused} />}\n", "", PAGE, BACK),
  ("nobody hears that it comes back", N, "        title: `${node} is ${removalWord(back)}`,\n", '        title: "",\n', PAGE, BACK),
  # What there is to do.
  ("one that is out can be removed", N, "{!(removal && isRemoved(removal)) && (", "{removal !== null && (", PAGE, CAN),
  ("one that comes back can be had back", N, "{removal && !comesBack(removal) && (", "{removal && (", PAGE, CAN),
  ("one that goes down for it takes orders", S + "NodeOrders.tsx", "  if (!asking && staysDown(removalOf(answer, node.id))) return null;\n", "", PAGE, CAN),
  ("one that is out can be started", S + "NodeOrders.tsx", "(!startsNow(away) || staysDown(removalOf(answer, away.node)))", "!startsNow(away)", PAGE, CAN),
  ("one that is down can't be had back", F, "      <NodeRemovalActions node={id} answer={answer} onTold={onTold} />\n", "", PAGE, CAN),
  # What is said of it.
  ("nothing says how far it is", F, "      {removal && <RemovalNote removal={removal} now={now} />}\n", "", PAGE, FAR),
  ("one that is out waits for its start", F, "{away && (!staysDown(removal) || underWay(away)) && <", "{away && <", PAGE, FAR),
  ("what one on its way down does is left out", F, "{away && (!staysDown(removal) || underWay(away)) && <", "{away && !staysDown(removal) && <", PAGE, FAR),
  ("one that is out is called stopped", S + "GoneNodes.tsx", "  if (removal) return <RemovalTag removal={removal} />;\n", "", PAGE, FAR),
  ("one at work isn't called removed", F, "      {removal ? (\n        <RemovalTag removal={removal} />\n      ) : away ? (\n", "      {away ? (\n", PAGE, FAR),
  ("who asked is left out", N, " by {who}, {relTime(removal.at, now)}.", ", {relTime(removal.at, now)}.", PAGE, FAR),
  ("nobody hears who asked for it", N, "Asked for by {who}, {relTime(removal.at, now)}.", "Asked for {relTime(removal.at, now)}.", PAGE, FAR),
  ("no list names it", F, "          <RemovedNodes answer={data} now={now} />\n", "", PAGE, LISTED),
  ("it takes no work as well", F, "away={data.away.filter((a) => !removalOf(data, a.node))}", "away={data.away}", PAGE, LISTED),
  ("it is gone as well", F, "...[...(data?.away ?? []), ...(data?.removals ?? [])].map(", "...[...(data?.away ?? [])].map(", PAGE, LISTED),
  ("what one that comes back does is left out", N, "const away = comesBack(r) && answer", "const away = !comesBack(r) && answer", PAGE, LISTED),
  ("a list of none is drawn", N, "  if (removals.length === 0) return null;\n", "", PAGE, LISTED),
  ("it is read as seldom as a fleet at rest", S + "useFleet.ts", " || data.removals.some((r) => isGoing(r) && !r.waits)", "", PAGE, READ),
  ("one that waits is read every moment", S + "useFleet.ts", "isGoing(r) && !r.waits", "isGoing(r)", PAGE, READ),
  ("one that is out is read every moment", S + "useFleet.ts", "isGoing(r) && !r.waits", "!r.waits", PAGE, READ),
  # The broker's panel.
  ("a voter nobody can name is a node", S + "FleetBroker.tsx", '=> node === "" || live.has(node);', "=> live.has(node);", BROKER, PEER),
  ("one that lives on as a leaf is removed", S + "FleetBroker.tsx", '=> node === "" || live.has(node);', '=> node === "";', BROKER, ALONE),
  ("a dead member leaves the group alone", S + "FleetBroker.tsx", '=> node === "" || live.has(node);', "=> true || live.has(node);", BROKER, WHOLE),
  ("it is taken out before anybody typed", S + "FleetBroker.tsx", "  const confirmed = typed.trim() === id;\n", "  const confirmed = true;\n", BROKER, TYPED),
  # Beside it.
  ("a node's settings may have changed by a look", S + "settingsChange.ts", "    tried: unmade?.tag === tag,\n", "    tried: true,\n", NODE, MAYBE),
  ("nobody hears that a node's may have changed", S + "settingsChange.ts", "    tried: unmade?.tag === tag,\n", "    tried: false,\n", NODE, MAYBE),
  ("the fleet's settings may have changed by a look", S + "FleetSettingReview.tsx", 'tried ? LOST : ""', "LOST", FLEET, MAYBE),
  ("nobody hears that the fleet's may have changed", S + "FleetSettingReview.tsx", 'tried ? LOST : ""', '""', FLEET, MAYBE),
  ("a removed node can be readmitted by itself", S + "Retention.tsx", "                if (n.removal) {\n", '                if (n.removal === "folding") {\n', GESTURE, OPENS),
  ("a removed node is called stopped", S + "Retention.tsx", "                  {n.removal ? (\n                    <RemovalTag removal={{ step: n.removal }} />\n                  ) : n.away ? (\n", "                  {n.away ? (\n", GESTURE, OPENS),
  ("a removed node is called evicted", S + "Retention.tsx", "{n.evicted && !n.removal && <Tombstone", "{n.evicted && <Tombstone", GESTURE, OPENS),
  ("a removed node is counted and not live", S + "Retention.tsx", "!n.away && !n.removal && data.presence_readable", "!n.away && data.presence_readable", GESTURE, OPENS),
  ("an eviction leads to the list", S + "GateDialog.tsx", 'href={href(["settings", "nodes", node])}', 'href={href(["settings", "nodes"])}', GATE, WAY),
]

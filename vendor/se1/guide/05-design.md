# 5. Design

What software is made of, why it costs what it costs, and the handful of ideas that make a hundred
smaller rules stop being arbitrary.

---

### <a id="d1"></a>SE1/D1. State is the material

*Since v1.0 (2026-10-20).*

> **Quick:** Code is the description; what runs is state plus the rules that change it. State outlives its code, is shared, ages, and changes while observed. Difficulty is how much state a change can reach; list every piece: owner, copies, how stale, what the user sees meanwhile.

Every discipline has a material whose properties explain its rules. Software's material is not
code; code is the description. What actually runs is **state, plus the rules that change it.**

A pure function — inputs in, value out — is easy in a way you may not have noticed. Call it again,
get the same answer; write down an input and an expected output, and that test is true forever.
State has four properties, and each takes something away:

- **It persists.** It outlives the code that wrote it, so new code meets data written by old code
  that you cannot re-run. That is the whole migration problem.
- **It is shared.** Two parties read the same value and can disagree about what it is right now.
- **It ages.** A value true when read may be false when used. The type system knows nothing about
  freshness.
- **It changes while being observed.** Two writers, one value, no agreed order.

> **The difficulty of a system is not how many features it has. It is how much state a change can
> reach.** That is what "coupling" actually means.

Make a list of every piece of state in your system: who owns it, who else has a copy, how stale a
copy may be, and what a user sees while it is wrong. Twenty minutes, and roughly none of it is
visible in a class diagram. Then notice which components hold no state at all — those are the ones
that will stay easy.

> **Ask:** "How much state can this change reach?"

### <a id="d2"></a>SE1/D2. Anything that might be out of date is a cache

*Since v1.0 (2026-10-20).*

> **Quick:** A cache is any copy that might not match the original: a fetched variable, a count column, a login token carrying a role. Naming it one asks the right questions: how stale can it get, how would you know, what does the user see meanwhile?

A cache is not something you install. It is **any copy of state that might not match the original**
— a variable holding something fetched five minutes ago, an array a timer refreshes, a count column
that duplicates what could be counted from other rows, a login token. Call it a cache and you
inherit the right questions: *how stale can it get, how would you know, and what happens to the user
while it is wrong?*

The same decision, made twice in opposite directions:

- **A signed login token carrying the user's role is a cache** with an eight-hour lifetime and no
  invalidation. Demote someone and they keep their old permissions until it expires. Described as
  "authentication," that is a quirk. Described accurately, it tells you exactly what can go wrong.
- **A device registry re-read on every poll** is a copy at most one poll old, chosen on purpose, so
  that revoking a compromised device takes effect within one poll — with nothing to invalidate.

Neither is universally right. Being able to say which one you chose, and what it costs, is the
skill. And how stale a permission may be is a requirement, not an implementation detail: ask the
client how long a demoted user may keep their old access. If the answer is "not at all," shorten the
token's lifetime, re-check the user's role on sensitive actions, or keep a revocation list the
server consults — each is a different price for the same answer.

> **Ask:** "What is this a copy of, and how stale can it get?"

### <a id="d3"></a>SE1/D3. There is no single "now"

*Since v1.0 (2026-10-20).*

> **Quick:** Once state lives in two places, each copy is locally correct and they disagree. Ask not how to sync them but how wrong each may be and who gets told. A message may not arrive, or arrive twice, or out of order; a returned call does not prove the write.

Once state lives in two places joined by a network, there is no shared present. The sensor knows a
count; the collector knows what the sensor said four seconds ago; the browser knows what the server
said three seconds before that. All three are locally correct, and they disagree.

Keeping every copy exactly in sync is possible only at a steep price — every read waits on
coordination, and when the network between the copies breaks, the system must either stop
answering or risk answering differently in two places. So for most data the design
question is not "keep them in sync." It is:

> **How wrong may each copy be, and who gets told?**

Freshness and correctness are different properties: at peak arrival, a count that is fresh by the
clock can already be wrong by a dozen spaces.

Beliefs that feel like K0 and are K3:

| The belief                                    | Reality                                                          |
| --------------------------------------------- | ---------------------------------------------------------------- |
| The message arrives                           | It may not. Every call needs an explicit timeout.                |
| It arrives once                               | A retry means it may arrive twice.                               |
| It arrives in order                           | Two paths, two latencies, no guarantee.                          |
| The clock is right                            | A skewed clock produces plausible data with a valid signature.   |
| The write succeeded because the call returned | The response may be what got lost.                               |

> **Ask:** "How wrong may this copy be, and who finds out when it is?"

### <a id="d4"></a>SE1/D4. Make operations idempotent

*Since v1.0 (2026-10-20).*

> **Quick:** Make doing it twice equal doing it once, so "did that go through?" stops mattering. "Set to 37" is idempotent; "one car arrived" is not: the caller supplies a key, and the same key twice is one operation. For ordering, carry a sequence number.

The defense against "it may arrive twice" is a design technique, not a warning: make doing it twice
equal doing it once, and "did that go through?" stops being a question you have to answer.

*"Set available to 37"* is idempotent. *"One car arrived"* is not. Where an operation is inherently
not idempotent — *hold one space* — the request carries a key generated by the caller, and the same
key twice is the same hold once.

Idempotence handles duplicates, not order. If "set to 37" and then "set to 36" can arrive reversed,
carry a sequence number or version with each message and ignore anything older than what you have.

> **Ask:** "What happens if this request is sent twice?"

### <a id="d5"></a>SE1/D5. Wall-clock time and elapsed time are different instruments

*Changed in v1.6 (2026-11-04).*

> **Quick:** Wall-clock says when; a monotonic counter says how long. Compute staleness from elapsed times only (sender's reported age plus receiver's hold); receipt time alone is not enough, since a frozen sender gets a fresh receipt on every poll. Keep wall-clock too, so a disagreement reveals a broken sender. Record past moments in UTC, future local times with zone; decide what a day is; test the boundaries.

Split *"how old is this?"* into two fields:

- **Wall-clock time** — when the value was taken. Meaningful across machines, and a lie whenever the
  clock is wrong.
- **Elapsed time from a monotonic source** — a counter that only moves forward and does not jump
  when the clock is corrected. Meaningless across machines, and not forgeable by a bad clock.

Compute staleness from elapsed times only: the age the sender reports for its value (measured on its
monotonic clock), plus the time since the receiver got it (measured on the receiver's). A sender
with a fast wall clock then cannot make old data look fresh — and note that the receipt time alone
is not enough, because a frozen sender gets a fresh receipt on every poll. Keep the wall-clock
timestamps too, because **two independent clocks are what make disagreement detectable at all**:
when the wall-clock gap and the elapsed times disagree, the conclusion is that something on the
sender is broken — its clock, or what it reports — not merely that the data is old. Either way, the
reading is not shown as current.

A worked example. A sensor takes a count, and ten seconds later by its own monotonic clock sends it
with `age = 10 s` and a wall-clock timestamp. The collector receives it at 12:00:10 by its own wall
clock and holds it for 5 seconds by its monotonic clock. The value is 10 + 5 = 15 seconds old — no
wall clock involved. The collector expects the timestamp to say about 12:00:00 (receipt minus age).
If it says 12:02:00 instead, the age is still right, and the two-minute gap is how you learn the
sensor's clock is broken.

Wall clocks jump — corrected by time synchronization, adjusted for leap seconds — and local time is
worse: twice a year an hour never happens and an hour happens twice. So record a moment that has happened in
UTC, keeping its offset if the local time matters, and convert to local at the edges, once. Keep a future local time as
local time and zone, because the rules can change before it arrives. Decide what a "day" is and write it down: where
clocks change, some days are not 24 hours long. Test across the boundaries.
Almost every time bug is one instrument used where the other was required.

> **Ask:** "Which clock is this, what happens when it jumps, and what is a day here?"

### <a id="d6"></a>SE1/D6. Derive instead of store; name the authority; record why

*Since v1.0 (2026-10-20).*

> **Quick:** Anything computed cannot go stale: derive in one shared place rather than storing copies. Any value that exists twice needs a sentence saying which wins and that a mismatch is a fault. Put age in the data as a field. Record what a decision was based on.

- **Derive instead of store.** Anything computed cannot go stale. Compute `available` as
  `capacity − occupancy` in one piece of SQL that every query reuses, and never in the browser. One
  place can be wrong instead of five.
- **Say which copy is authoritative.** If a sensor reports a lot's capacity and the database also
  holds it, write down that the database wins and *a mismatch is a fault, not a correction.* Any
  value that exists twice needs this sentence somewhere.
- **Put state's age in the data, not just the label.** An `age_ms` field can be tested; "last
  updated" in the corner of a page cannot.
- **Record what a decision was based on.** *"Marked lot 3 stale: age 47s exceeded threshold 15s,"*
  not *"sensor returned 200."* State that explains itself is state you can debug a week later.

> **Ask:** "Which copy is authoritative — and could this be computed instead of stored?"

### <a id="d7"></a>SE1/D7. Serve, don't rule: keep the logic away from the I/O

*Since v1.0 (2026-10-20).*

> **Quick:** Ruling code touches the world: sensor, socket, database, clock, globals. Serving code takes values and returns values. Keep ruling to a few thin lines at the edges; put the logic in pure functions testable with plain numbers. Hard to test means a rule is tangled into the serve.

The phrase comes from embedded testing. Code that **rules** commands the world: it reads the sensor,
the socket, the database, the clock, a global. Code that **serves** answers questions: a pure
function that takes values and returns values. Keep the ruling to a few thin lines at the edges, and
put the logic in functions that serve.

```js
// Rules and serves at once: untestable without a live store and a frozen clock.
function staleLots(store) {
  return store.latest()
    .filter(r => performance.now() - r.receivedMs + r.heldMs > 15000)
    .map(r => r.id);
}

// Split: the logic serves; one thin function rules.
function staleIds(readings, nowMs, thresholdMs) {           // pure — test it with plain arrays
  return readings.filter(r => nowMs - r.receivedMs + r.heldMs > thresholdMs).map(r => r.id);
}
function staleLotsNow(store) {                               // the only line that touches the world
  return staleIds(store.latest(), performance.now(), 15000);
}
```

(`receivedMs` is the receiver's monotonic clock when the reading arrived, and `heldMs` is the age the
sender reported for it: elapsed times only, as [SE1/D5](#d5) requires.)

The split costs essentially nothing at run time — it is the same work, arranged differently — and
the pure half can now be tested against numbers you chose.

- A signature's signing string is a pure function of the message, so the signing test needs no key,
  no device, and no network.
- Clock skew is arithmetic on three numbers a test can choose: when the receiver got the message,
  when the sender's clock says it took the value, and how long the sender says it has held the value
  since. If the sender's clock is right, `(received − taken) − held` is about zero (just the network
  delay); if not, that difference is the skew.
- A component built as a library can be called in-process with a fetch function that lies.
- A layer that holds no state at all has tests that are free.

**The ratio of serve to rule is the testability of a design**, and the diagnostic runs backwards: if
something is hard to test, look for the rule tangled into the serve.

> **Ask:** "What is the rule here, and what could serve?"

### <a id="d8"></a>SE1/D8. Separate essential complexity from accidental complexity

*Since v1.0 (2026-10-20).*

> **Quick:** Essential complexity is in the problem (sensors lie, clocks disagree); accidental is yours (the bundler, five layers of indirection). What requirement would have to disappear for this to go away? "None" means accidental, and it must justify its carry; yours is invisible to you because you understand it.

**Essential complexity is in the problem.** It survives every rewrite, framework, language, and
model: sensors lie, clocks disagree, networks drop requests, users speak eight languages, devices
cannot all be upgraded at once. You cannot engineer it away; you can only decide where to handle it.

**Accidental complexity is yours.** The build step, the bundler, the ORM, the five layers of
indirection, the config format invented on a Tuesday. Real work, needing maintenance, demanded by
nobody.

> **What requirement would have to disappear for this complexity to go away?**

If you can name one, the complexity is essential, and the conversation is with the client about
whether that requirement is worth its price. If the honest answer is "none," it is accidental, and
it must justify its carrying cost ([SE1/D12](05-design.md#d12)). Most design arguments are
**category disputes conducted as taste disputes** — "this is too complicated" versus "the problem is
complicated" — and the question turns an argument with no end into a question with an answer.

The trap: **accidental complexity you introduced is invisible to you, because you understand it.**
It is charged to strangers, and in about a month, to you. "It's simple once you know how it works"
is not a defense. Everything is.

The best move against accidental complexity is to make it not exist. To sign a message, both sides
must turn it into exactly the same bytes; two JSON encoders can order keys or format numbers
differently, so "sign the JSON" is a genuinely hard problem. Signing an explicit string —
`lot|count|time`, fields in a fixed order — avoids the problem instead of solving it. Likewise, one
cryptographic algorithm for every job is one thing to learn and no parameters to get wrong.

Write your system's essential complexity on one page, five to fifteen lines, each traceable to a
requirement. Anything you maintain that is not on that page should be able to say why it exists.

> **Ask:** "What requirement would have to disappear for this to go away?"

### <a id="d9"></a>SE1/D9. Conceptual integrity: one coherent design beats every good idea

*Changed in v1.6 (2026-11-04).*

> **Quick:** People understand a system by guessing the next part from the last; once guessing stops working it is unmaintainable. One thing, one word; one word, one thing; a new noun is a decision. One person holds the shape and says no, even to good ideas; agents author, humans own it.

People understand systems **by analogy**: learn how one part works, then guess how the next part
works. Coherence is what makes the guess right. Every place the guess fails is something to memorize
instead, and after a few dozen exceptions people stop reasoning and start copying whatever nearby
code seems to work. **A codebase becomes unmaintainable when guessing stops working** — which can
happen at a few thousand lines, long before it is "large."

**It shows up first in vocabulary**, the cheapest thing to get right:

- **One thing, one word.** If the client says "lot," the schema says "facility," and the UI says
  "garage," you have three mental models and a translation layer that lives in one person's head.
- **One word, one thing.** Worse, because silent. If `status` means both *the sensor's assessment of
  itself* and *whether the collector can reach the sensor*, every consumer inherits the confusion.
  (A sensor cannot report that it is offline — if it can answer, it is not offline. Reachability is
  a conclusion the consumer draws, so it gets its own name.)

Keep a glossary of ten to thirty terms at the top of the requirements. Treat a **new noun** as an
event that needs a decision: a new thing, or a second name for a thing we have?

**It shows up second in uniformity.** One error envelope on every endpoint. Retryability stated
explicitly rather than inferred from a status code. One README per component, all the same form.
Stable IDs that grep from a test back to the sentence that demanded it. **If everything is uniform,
the one weird thing is a signal. If nothing is uniform, the weird thing is invisible.** An exception
is fine when it is written down with its reason.

**Somebody has to hold it.** Coherence lives *between* the parts, so no amount of careful local work
produces it and no test checks it. One person holds the fundamental shape, and most of that job is saying
no — especially to good ideas ([SE1/H3](09-people.md#h3)). This is also why agents author and humans
own the structure: each agent session sees a part, and ten locally reasonable designs compose into
something nobody can hold ([SE1/A8](10-agents.md#a8)).

**Coherent around what? The mission.** At the top of the requirements, it states broadly the
intentions this project is aimed at, the requirements built on it make them specific, and only the
client can change it. Next comes the fundamental shape, the versioned and heavy aesthetic that decides what belongs
here, through a few guidelines; a sign it is working is that someone can guess the next part from the last. With it go who holds
it, what it says no to, and the exceptions. It changes only by a new version, and moving it can move
everything built on it ([SE1/W14](08-work.md#w14)). **A fundamental shape iterates toward finished ([SE1/A12](10-agents.md#a12)), and unstated, assume it does.** One that does not
means nothing built on it can finish either, so using it is worth an unending spend of attention, by humans and agents. The medicine is long-term support, expressed in
software as patch releases: what is built on it pins a release that takes fixes and no new meaning, and can finish there. Mission and fundamental shape are requirements, the heaviest to move. Unwritten, the fundamental shape leaves with the person holding it, and no summary can carry what was
never written. A good idea that serves the mission and breaks the fundamental shape gets a no, and so does one
that fits the fundamental shape and serves nothing. A mission rarely has a test that can pass it
([SE1/U10](02-unknowing.md#u10)).

> **Ask:** "Is that the same thing we called something else on Tuesday?"

### <a id="d10"></a>SE1/D10. Locality of reasoning: use a part correctly without reading inside it

*Since v1.0 (2026-10-20).*

> **Quick:** Can you use it correctly without reading inside? If not, the boundary is a lie. Leaks: failure (a timeout behind "returns a number"), time (a read that is a round-trip), meaning (200 OK is not "current"), trust. A contract that does not say how it fails has said nothing.

The usual justification for interfaces is reuse. That reason is weaker than it sounds: reuse is a
bonus when it happens, and code bent to serve two callers that only look alike can end up worse at
both jobs. The real reason is arithmetic about human memory: nobody can hold a large system in their
head, so **correctness has to be establishable in pieces.** Check that A honors its contract,
separately check B, then use them together without re-reading A.

> **The test of an abstraction: can you use it correctly without reading its implementation?**

If you have to look inside to use it right, it is a function call with extra steps, and the boundary
it advertises is a lie — worse than no boundary, because a reader who trusts it is wrong in a way
they had no reason to check.

Abstractions fail the same way every time — something true inside escapes outside:

| Leak     | What it looks like                                                                    |
| -------- | ------------------------------------------------------------------------------------- |
| Failure  | A call whose contract says "returns a number" and whose reality includes a timeout.   |
| Time     | Something that looks like reading a variable and is a network round-trip.             |
| Meaning  | `200 OK` means the request succeeded, not that the data is *current*.                 |
| Trust    | Valid signature, plausible data, clock off by minutes: everything verifies, and the conclusion is wrong. |

**A contract that does not state how it fails has not stated anything**
([SE1/R6](04-requirements.md#r6)).

What locality justifies:

- **A dependency rule, checked mechanically.** For example: number the layers — shared definitions
  at 0, libraries at 1, running services at 2 — and let a folder import only from a lower number. A
  script that fails the build on a violation keeps it true; without one, folder boundaries become
  decoration within a month.
- **A contract that exists before its consumers**, so two people can build both sides without
  talking ([SE1/W5](08-work.md#w5)).
- **Conformance checkable from outside**: anything claiming to be a sensor can be verified against
  the specification without reading its source.
- **Choosing a library over a service on purpose** when a network hop would add a timeout and an
  outage that stops everything.

> **Ask:** "Can I use this without reading inside it — and does its contract say how it fails?"

### <a id="d11"></a>SE1/D11. Once someone depends on an interface, it is a promise

*Since v1.0 (2026-10-20).*

> **Quick:** Renaming a variable is free; a format with data in it, a published URL, a distributed key are one-way doors. Once a second party depends on an interface it is a promise: changing a field's meaning is breaking even with the type unchanged, so version or rename.

Renaming a variable is free to undo. A data format with data in it, a published URL, a distributed
key, an artifact someone installed — those are **one-way doors**, and they get careful, front-loaded
work ([SE1/W4](08-work.md#w4) says how to choose). Most arguments in software are conducted at the
wrong intensity for their reversibility. On a class project the one-way door is usually the
database: renaming a column is free until you have entered real data, and then it is a migration.

**The moment a second party depends on your interface, it stops being a decision and becomes a
promise.** Versioning is the mechanism for keeping the promise while still being allowed to change:
changing the *meaning* of an existing field is breaking even if its type is unchanged, so it needs a
new version or a new name.

> **Ask:** "Is this a one-way door? Who already depends on it?"

### <a id="d12"></a>SE1/D12. Software is capital you carry

*Since v1.0 (2026-10-20).*

> **Quick:** cost = build + carry × lifetime. Carry (every future reader, upgrade, CVE week) never shows on a schedule. A dependency is a permanent obligation; adding one is a proposal. Deletion is the highest-return work nobody schedules; ask each iteration. Data is heaviest; decide retention now.

> **cost = build + (carry × lifetime)**

**Carry** is everything paid for as long as the code exists: every future reader routing around it,
review time, dependency upgrades, security surface, onboarding, and the chance it breaks a neighbor.
None of it appears on a schedule. Most of the money in this industry goes there.

- **"Should we build this?" was never a build-cost question.** An afternoon's feature that lives
  five years is not an afternoon's decision.
- **Every dependency is a permanent obligation** — learned, trusted, audited, updated, forever,
  including the week a security vulnerability is published against it (a CVE). Adding one is a
  proposal, not a decision.
- **Deletion is usually the highest-return work available, and nobody schedules it.** So schedule
  it: at the end of every iteration, ask *what can we delete?*
- **Sunk cost is sunk.** The only live question is what code costs *from here*.
- **Declared carry is fine.** Technical debt is carry you took on knowingly, to be repaid. Unknowing
  carry is not debt; it is just cost. A `Deferred` list makes absence a decision instead of a gap
  ([SE1/R9](04-requirements.md#r9)).

**Data is the heaviest thing you own.** Code can be rewritten in an afternoon; data cannot. Twenty
readings a second is 630 million rows a year — and a migration that scans that table may no longer
fit in any maintenance window you have. The data you accumulate can *remove* future options, not
just make them expensive. Decide what to keep: record state transitions always, sample the
uneventful steady state, and execute retention as a policy.

> **Ask:** "What does this cost us every week for the next two years — and what can we delete?"

### <a id="d13"></a>SE1/D13. Provenance: who said this, and can I check it later without asking them again?

*Since v1.0 (2026-10-20).*

> **Quick:** Evidence is "signed by a key in the registry, here is the check," not a feeling. A signature proves who said it and that it was unaltered, not that it is true. A human signature, "I read this and stand behind it," cannot be delegated.

Every claim in a system has an author — a reading, a log record, a release artifact, a commit. The
same question applies at every layer. Where the answer must hold up without trusting the network or
the storage, the structure is usually the same: **a registry mapping identities to public keys, with
enrollment and revocation.** A device registry and a list of allowed commit signers are the same
object one layer apart.

(A digital signature is a short value computed from a message with a private key; anyone with the
matching public key can check that the message came from the key's holder and was not altered.)

Provenance turns "I'm sure this came from the sensor" — a feeling — into "this is signed by a key in
the registry, and here is the check" — evidence. Note what it proves: *who* said it and that it was
not altered, not that it is *true*. A correctly signed reading from a sensor with a skewed clock is
still wrong ([SE1/D10](#d10)), so provenance is necessary for trust, not sufficient. Keep identities
distinct — the device, the human caller, the key that signs a release, the artifact itself — so that
stealing one does not grant the others. An administrator's password is typed often and stored in
many places; if it could also sign software releases, anyone who phished it could ship malware to
every device.

On the human side, a signature is a person saying *I have read this and I stand behind it.* That
cannot be delegated, and capable agents make it more important rather than less
([SE1/A7](10-agents.md#a7)).

> **Ask:** "Who said this, and how would I check?"

### <a id="d14"></a>SE1/D14. Choose the fundamental shape from the problem, and make it predict

*New in v1.8 (2026-12-03).*

> **Quick:** Requirements are unknowing in the world; the fundamental shape is unknowing in software, and a fluent wrong one passes every check. Read it off the problem: who owns the state, whose model it is, what differs only in data, where a rule would live. Each item names its force and what it refuses; a pattern's name is a claim to test. Before building, get a rival written without seeing yours, and predict where five changes land.

Requirements are unknowing in the world, and the guide spends a chapter on drawing them out. The
fundamental shape ([SE1/D9](#d9)) is unknowing in software: the first design decision, kept with the
requirements because it is versioned like one. An expert chooses it by recognition. Everyone else,
an agent included, chooses it by fluency, and a shape chosen that way arrives confident, is accepted
in conversation, and passes every check, because nothing checks it
([SE1/A2](10-agents.md#a2)). The holder does not need to know the right shape. The holder needs a
statement that can be caught being wrong.

**Read the forces off the problem before naming anything.** Each question is one this chapter
already asks; here its answer decides structure.

| Ask of the problem | What the answer settles |
| ------------------ | ----------------------- |
| Does anything here change state, and who owns it? ([SE1/D1](#d1)) | Nothing changes: no lifecycle to model. A copy needs an age, not a guard. |
| Is the model ours, or someone else's? ([SE1/D2](#d2), [SE1/D6](#d6)) | Theirs: conform, and keep their spelling at one edge. Ours: translate at the border. |
| Do many cases differ only in data? | One table of cases and one piece of code, not a copy of the code per case. |
| Are there rules people argue about? ([SE1/D7](#d7)) | A place for rules that touches nothing else. |
| Does a word change meaning somewhere? ([SE1/D9](#d9)) | A border there, and a name for what crosses it. |
| Is there more than one surface, or more than one source? ([SE1/D10](#d10)) | A contract at that edge, and only at that edge. |
| Who must read this, and how much at once? ([SE1/D15](#d15)) | How small each part must be: no larger than one reader can hold. |
| Is history a requirement, or will outsiders extend it? ([SE1/D11](#d11)) | A published format: a one-way door, taken on purpose. |

**Most of choosing a shape is finding the Claim-Boundary Domains** ([SE1/D15](#d15)): the answers above are where
they come from. Other shapes are used inside or around domains, or instead of them when there is a
reason, and the reason is written down.

**A structure whose force is absent is accidental complexity** ([SE1/D8](#d8)), however well it is
built.

**Write each item so it can be judged from outside the logic:** from the imports, the glossary, and
where a diff lands. It says what the system is for or who owns what, names the force that calls for
it, and has something it refuses. "Three layers in every package" is a layout: it belongs in the
design, and it would be true of a system with a different purpose.

**A borrowed name is a claim.** A pattern's name carries a purpose, and the name is easy to use
without it. Ask what the named thing is for, and whether that is here. An anticorruption layer
exists to keep a foreign model out; one whose output has its input's model keeps nothing out. A
repository with `save` in a system that never writes guards a change that cannot happen.

**Get a rival before you build.** One author's shape, a person's or an agent's, is a single
unchecked reading, and agreeing with it in conversation checks nothing. Give someone who has not
seen it only the problem and the code as it stands, and ask for the shape that the best advocate of
a different answer would defend. Where the two disagree is the decision, now visible to a holder who
is not an expert.

**Then make it predict.** Before building, name five likely changes and write where each lands.
A likely change usually lands in one Claim-Boundary Domain. One that lands in two is a reason to look:
a change to a published contract touches its owner and its callers, and that is essential; edits that
keep crossing for no such reason say a border is wrong or a domain is too big. After each real change, tag every edit: *essential* (any shape would need it), *shape* (this
structure needs it), or *incidental*. A shape edit that recurs is the shape's price, and the
question is whether its force is still there. Where behavior can be recorded from outside and
building is cheap, build both shapes against the same record and make the same change to each
([SE1/H10](09-people.md#h10)): the record makes the choice undoable, which a discussion does not.

*Who claims this, and what would show it wrong.* Drafted by Claude Fable 5.2 with the author,
2026-11-11, from one field report with no trial
([GAPS](../GAPS.md#field-report-dnd-5e-api-kotlin-2026-11-11)): one project, one owner, agents of
one family. The reading row and the one-domain test came from
a second field project (issue #13). The table is general practice recalled by an agent, and nothing in it was measured.
*Wrong if:* a holder who is not an expert, following this, still accepts a shape that names a
pattern without its purpose; or predictions written beforehand say no more about where changes land
than the pattern's name did.

> **Ask:** "Which fact about the problem calls for this, and where did we say the next change would land?"

### <a id="d15"></a>SE1/D15. Prefer Claim-Boundary Domains: a vocabulary, a boundary, and claims

*Changed in v1.9 (2026-12-06).*

> **Quick:** Unless there is a reason not to, build from Claim-Boundary Domains; a simple thing is one small one. Each is a small precise vocabulary, a boundary (its API or ABI), and claims written in that vocabulary about that boundary. Use one through its boundary and claims, never its inside. A claim on a vague word cannot be shown false, and every added word makes claims costlier to check. Check a change in three rings: the domain's own check, which can only refuse; the neighboring domains check, every test that crosses its boundary, which gives the verdict on a change inside; and the whole check, nothing skipped, before a release. A failure an outer ring finds first is a test missing from the inner one. Version a domain in the pieces its users use, so that an addition elsewhere re-tests nothing.

Nobody can reason about a large thing all at once, agents included, and there are many ways to
manage that: layers, services, pipelines, objects, events, a framework's conventions. This guide
prefers domains, and takes them as the default. The bet is that this is how reasoning scales: each
part can be understood alone, and used by others without their redoing that work. A simple program fits the same frame: it
is one domain, small enough to need no others.

**Today agents hold a great deal together that no boundary does.** A session reads the insides,
rebuilds what a claim would have said, relies on it, and forgets; the next session does it again.
Each time it costs attention ([SE1/A12](10-agents.md#a12)), and each time it rebuilds wrongly it
hands back a K3 that looks like working code ([SE1/A2](10-agents.md#a2)). That is a crutch, and it
works until the parts outgrow what one context can read. The claims, written down once, are what
lets it be put down.

**Finding the domains is structuring the solution.** Domain-driven design (Evans) is reasoning about
the problem: whose words these are, where a meaning changes, what must hold, and who owns it. A
Claim-Boundary Domain is what that reasoning produces: the words become its vocabulary, the place a
meaning changes becomes a boundary, and what must hold becomes its claims. They are different, as an
activity and its product, and the same, because it is one piece of reasoning. A boundary drawn
without the reasoning is a guess; reasoning that ends without claims is not finished. The questions
that find them are in [SE1/D14](#d14). Below, "domain" is short for it; the client's
subject, as in "domain expert", is a different thing.

**It is a preference, not a law.** A team may choose another strategy, or a codebase may already
have one, and the code still gets written. Then the questions here are still worth asking inside
that strategy: what are the words, where is the boundary, what is claimed? Write the choice down as
part of the fundamental shape ([SE1/D9](#d9)), with its reason, so the next reader knows which bet
was made.

**A domain is what makes reasoning small.** It has three parts:

- **A vocabulary:** a few concepts, each with one precise meaning ([SE1/D9](#d9)). This is the
  shared language of Evans's *Domain-Driven Design*, given a job: every claim is written in it.
- **A boundary:** the API or ABI. What can be called, what each call takes and gives back, and how
  it fails ([SE1/D10](#d10)). One area where a word keeps one meaning (Evans's bounded context) may
  hold several.
- **Claims:** what holds, said only through the boundary, never of what is inside it. Its
  **invariant**, true between any two calls; each operation's **contract**; and its **laws**, what
  holds between operations ("after a payment that covers it, the balance is 0"). They are written
  down beside the boundary and versioned with it: changing a claim changes the interface
  ([SE1/D11](#d11)).

**A simple, precise vocabulary is the first sign of a simple domain.** A claim that rests on a vague
word has nothing that could make it false. A large vocabulary can be precise, and its claims
testable, but every word adds to what a reader must hold to check one. When the words will not
settle, the boundary is probably in the wrong place. A small example, whole:

| Part | An invoice, as a domain |
| ---- | ----------------------- |
| Words | *invoice*, *balance* (what is still owed, in cents), *payment*, *covers* (is at least the balance) |
| Boundary | `open(cents)`, `pay(cents)`, which fails on an amount that is not positive, and `balance()` |
| Claims | The balance is never negative. A payment that fails leaves the balance as it was. After a payment that covers it, the balance is 0. |

**Users reason from the boundary and the claims, and from nothing else.** If using a domain
correctly takes reading its implementation, the domain is unfinished: a claim is missing, or the
boundary is wrong. Fix the domain, not the user. A user who relies on what the code happens to do
today is holding a K3 ([SE1/U3](02-unknowing.md#u3)).

**The goal is reasoning that is simple, isolated, and documented.** Each domain is reasoned about
once, from the inside, by whoever owns it. Each user reasons from its claims alone, so a change
inside that keeps the claims breaks nobody. And the reasoning lives in the repository, not in a
head ([SE1/U6](02-unknowing.md#u6)).

**How far a claim can be trusted is a separate question.** A claim may be held by tests, which
check the cases they name ([SE1/T10](06-testing.md#t10)); proved, which covers every case; or only
stated, and then it is a K4 its users rest on, named as such ([SE1/U4](02-unknowing.md#u4)). The
discipline does not change with the evidence: users reason from the claims either way.

**Check a change in three widening rings, and let each one show where the ring inside it is thin.**

- **The domain's own check:** its tests or proofs of its claims, at its boundary. It needs nothing
  else built and answers in seconds. It can refuse a change, but it cannot pass one alone.
- **The neighboring domains check:** the domain's own check, and every test that reaches the domain
  across its boundary from a domain that uses it. A change inside a domain that keeps its boundary
  and claims can break only what crosses that boundary, provided it touches nothing shared outside
  it: a global, a signal's handling, the environment, a file another domain reads. Whatever it
  does touch is part of its boundary and needs a claim ([SE1/D10](#d10), [SE1/T5](06-testing.md#t5)).
  So this check gives the verdict on such a change. A change to the boundary or the claims also runs the neighbors' own checks again.
- **The whole check,** with nothing skipped, before every release.

In one measured domain, those took 7 seconds, 29, and 190 for the same change. A planted bug in the
wiring passed the domain's own check and failed the neighboring domains check ([GAPS](../GAPS.md#field-report-the-copy-domain-of-gosh-2026-12-06)).

**A failure that the neighboring domains check finds first is a finding about the domain's own
check.** A claim was stated but not tested at the boundary. Add that test inside the domain, and
watch it fail on the same break ([SE1/T3](06-testing.md#t3)), so the fast ring catches it next
time. Test what the claim is about: "a copy that is cut off does not send the saved part again"
shows in the bytes sent, never in the file at the end, which is the same either way. The edges,
where a domain's logic meets the world ([SE1/D7](#d7)), are where its own check is most likely thin.

**Skip only what cannot have changed, and say exactly what that is.** A test of a domain's claims runs
again when that domain's inside changes. A test that only uses a domain runs again when that
domain's boundary or claims change. A test that copies a file tests the copy domain, whatever it is
filed under. A list written by hand of what each test depends on drifts from what the test reads,
so derive it where you can. The whole check, with nothing skipped, catches a list that missed
something ([SE1/U7](02-unknowing.md#u7)).

**Make the unit of version the unit of use.** A user is tested again whenever something it
includes changes, just as an application is tested again when a library it links releases even a
minor version ([SE1/D11](#d11)). Put two unrelated things behind one boundary file, and adding to
one is a new version of both: every user of either is tested again. Split the boundary so each
user depends only on what it uses, and an addition elsewhere owes that user nothing. In one domain,
adding a decision to a header the edge included cost 27 seconds of checks, the edge's included.
In a header of its own it cost 1 second, because the edge does not use it. The same split lets two
people add two things at once without touching a common file, but only if nothing lists the parts
by hand. Lists kept sorted by hand still collided; lists derived from the files did not
([GAPS](../GAPS.md#field-report-parallel-changes-to-one-domain-2026-12-06)).

What it rests on: one field project that holds its parts by proof, a small teaching example, and
two trials of a small model working from claims alone, all by one author with agents of one family.
The three rings and the unit of version rest on one domain of that project: measured once, on one
machine, and in one trial of two parallel changes, one sample each.
What would show it wrong: a project that scaled further by another strategy, with no domains in this
sense, and whose next maintainer could still guess the next part from the last.

> **Ask:** "What are this domain's words, and what does it claim in them? Could someone use it
> correctly from those alone? Which of its claims does its own check miss that the neighboring
> domains check would catch?"

---

Next: [6. Testing](06-testing.md) — making tests worth trusting.

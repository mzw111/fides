# FIDES Simulation Plan & Codex Implementation Prompt

**Implementation checkpoint, 20 November 2026:** The minimum deterministic Python algorithm/queue model described in this plan now exists as `research/fog_sim_5_v1.py`, with a frozen protocol, explicit synthetic five-sensor observations, one constructed exact repeat, saved byte/timeline records, and independent verification in `results/fog_sim_5_v1/`. Its 256 kbit/s lossless serial link and event times are stipulated scenario inputs. There is no supplied Unity source project, real sensor/event-pair dataset, measured fog runtime, network telemetry, packet-loss experiment, energy estimate or 50-sensor result. Keep all later requirements below as planned work unless supported by new execution artifacts. The separate HSN/CEB/WABAD field-selection results do not validate this synthetic network model.

**Prepared:** 15 November 2026\
**Purpose:** Define what the FIDES simulation must actually demonstrate,
how to obtain defensible experimental results, and how Codex should
inspect and extend the current Unity forest scene.

------------------------------------------------------------------------

# Part A --- What the current screenshot tells us

The supplied screenshot shows a Unity Editor scene named
`forest-simulator-test` (Unity 2022.3.2f1, Windows). The visible Scene
view contains a forest/terrain environment, a camera, lighting, a
player/capsule object and several bird-related objects/prefabs visible
in the hierarchy/project area.

This is a useful **visual environment prototype**. It establishes that a
forest scene and bird-related assets are present.

The screenshot alone does **not** establish that the simulation
currently models: - deployed acoustic sensors with explicit IDs and
positions; - sensor-to-fog association or fog-node processing; - audio
capture events and their timestamps; - duplicate/near-duplicate
relationships between sensor observations; - network bandwidth, packet
loss, latency, queueing or transmission; - STRC, BirdNET, SNS or AFC
decisions connected to actual experiment outputs; - measured bandwidth
reduction or ecological-event retention; - a reproducible 50-sensor
experiment.

The white lines visible in the Scene view may be editor gizmos,
camera/frustum guides or other scene helpers. Do not label them as
sensor communication links until the Unity hierarchy/components confirm
that.

**Current evidence-based status:** the screenshot demonstrates a forest
visualization / scene prototype, not yet a validated FIDES network or
algorithm simulation.

------------------------------------------------------------------------

# Part B --- Define the simulation's research purpose

## B1. The simulation should answer a research question

The simulation must not merely show birds flying through a forest. It
must help answer:

> Under constrained transmission budgets, does the FIDES selection
> pipeline preserve more labeled ecological information than reasonable
> baseline policies while transmitting the same number of bytes?

A supporting systems question is:

> How do sensor density, duplicate-event frequency, bandwidth limits and
> event arrival patterns affect data reduction, event retention,
> queueing delay and delivery?

These questions align the simulation with the strongest near-term paper
direction: **equal-byte-budget ecological-information retention**. This
remains a proposed experiment until it is implemented and measured.

## B2. Separate the three kinds of simulation

Do not conflate these:

1.  **Visual/spatial simulation (Unity):** forest, terrain, sensor
    placement, bird/event locations, sensor coverage, fog nodes, routes
    and live playback of experiment events.
2.  **Algorithm simulation (Python):** STRC, BirdNET outputs, optional
    SNS/AFC policies, event selection, byte-budget accounting, queues
    and metrics. This should be the authoritative source of research
    numbers.
3.  **Network simulation (e.g. NS-3 or a properly implemented
    discrete-event network model):** packet-level or event-level
    bandwidth, delay, loss and link contention.

Unity can visualize the system, but a rendered scene does not itself
validate network performance. If NS-3 is not ready, use a transparent
Python discrete-event model and call it that. Do not claim NS-3 results.

------------------------------------------------------------------------

# Part C --- Minimum credible simulation architecture

## C1. Entities and their responsibilities

### 1. Forest environment

-   Terrain / forest area with configurable dimensions.
-   Sensor coordinates and optional fog-node coordinates.
-   Optional bird/event source coordinates.
-   Spatial distance is used only if the experiment explicitly models
    distance-dependent sensing or connectivity.

### 2. Acoustic sensor

Each sensor should have: - `sensor_id` - `x, y, z` or equivalent world
coordinates - `fog_node_id` - `capture_rate` or event-arrival
configuration - `available_bandwidth_bps` or link capacity -
`buffer_capacity_bytes` - `online/offline` state - optional
battery/energy fields only if energy is actually evaluated

A sensor should generate **event records**, not just move a bird model.
Each event record should include: - `event_id` - `source_recording_id` /
original audio ID - `sensor_id` - `timestamp` - `species_label` or
`unknown` - `ground_truth_event_class` - `audio_file` or feature
reference - `file_size_bytes` - `duration_seconds` -
`duplicate_group_id` (if the event is a duplicate/near-duplicate of
another capture) - `is_exact_duplicate` / `is_near_duplicate` /
`is_distinct` - `ground_truth_importance` only if a defensible
label/definition exists

Do not invent species labels, event rarity, sensor provenance or
duplicate relationships to make the scene look populated. Synthetic
events must be explicitly marked as synthetic and generated from a
documented seed/rule.

### 3. Fog node

-   `fog_node_id`
-   connected sensor IDs
-   processing queue
-   available processing capacity (optional if measured)
-   bandwidth budget / uplink capacity
-   selected events awaiting transmission
-   log of STRC/BirdNET/AFC decisions

### 4. Cloud receiver

-   receives transmitted event records
-   records receive timestamp and bytes
-   logs missing/dropped events
-   computes delivery and retention metrics against ground truth

## C2. Data flow to implement

``` text
Audio/event source
       |
       v
Sensor capture + metadata
       |
       v
Sensor buffer / uplink queue
       |
       v
Fog node
       |
       +--> STRC: identify redundant recordings
       |
       +--> BirdNET: semantic class/confidence (precomputed or actual inference)
       |
       +--> Optional SNS: acoustic OOD/novelty score (only if validated)
       |
       +--> Selection/scheduling policy
       |
       v
Bandwidth-constrained transmission queue
       |
       v
Cloud receiver
       |
       v
Ground-truth comparison + metrics
```

For a reproducible offline experiment, precompute STRC distances and
BirdNET outputs from the actual audio dataset. The simulation should
consume these recorded outputs rather than rerunning heavyweight
inference every Unity frame.

------------------------------------------------------------------------

# Part D --- Experiment design

## D1. Establish a controlled baseline first

Use the same event set, file sizes, labels, event arrival order and
bandwidth budget for every policy.

Required policy comparisons: 1. **No filtering / full transmission:**
upper-bound reference for event retention; report its total bytes. 2.
**Random selection:** random event selection under the same byte budget,
repeated over multiple seeds. 3. **BirdNET-confidence-only:** select
using the confidence rule, with byte-aware selection. 4. **STRC +
BirdNET policy:** remove validated duplicates, then select using the
declared BirdNET decision policy. 5. **Full FIDES policy:** include
SNS/AFC only if those components are implemented, their outputs are
meaningful, and their policy is clearly specified. 6. **Size-aware
baseline:** a simple byte-aware policy to reveal whether a method is
merely favoring smaller files.

Do not compare methods using a "same number of files" constraint when
the research question is bandwidth. Use **the same number of bytes**.
File count can be reported as a secondary metric.

## D2. Byte-budget sweep

Evaluate multiple budgets, for example: - 10% - 20% - 30% - 40% - 50% -
60% - 70% - 80%

Each percentage is a fraction of the total candidate audio bytes for the
same experiment set.

At each budget: - use the exact same candidate pool; - enforce the same
byte limit for all policies; - record selected event IDs and total
selected bytes; - report what fraction of ground-truth ecological
events/species detections survives; - repeat random baselines across
multiple seeds; - make the selection procedure deterministic for
non-random methods.

If the byte budget cannot fit the next event, specify whether the policy
skips it or stops. Apply the same rule consistently.

## D3. Scenarios to test

Start with a small scenario matrix. Avoid an elaborate 3D world before
the experiments work.

  --------------------------------------------------------------------------------------------
  Scenario               Sensors Duplicate rate Bandwidth       Event pattern  Purpose
  --------------- -------------- -------------- --------------- -------------- ---------------
  S0: sanity                   5             0% unconstrained   low load       Verify event
                                                                               accounting and
                                                                               full-delivery
                                                                               baseline

  S1: basic                   10  measured from fixed low       steady         Verify pipeline
                                        dataset                                under simple
                                                                               conditions

  S2: redundancy          10--20     controlled fixed low       simultaneous   Test STRC
                                         levels                 correlated     benefit
                                                                events         

  S3: congestion          20--50     measured / variable        bursty         Test queueing
                                     controlled                 arrivals       and scheduling

  S4:                     20--50     measured / intermittent    bursty         Test buffering,
  disconnection                      controlled                                drops and
                                                                               recovery

  S5: scale                   50       declared multiple        mixed          Scalability
                                                budgets                        test, only
                                                                               after smaller
                                                                               cases pass
  --------------------------------------------------------------------------------------------

For controlled synthetic scenarios, use documented duplicate rates such
as 0%, 10%, 25%, and 50%. Clearly separate these synthetic stress tests
from results on the real audio dataset.

## D4. How to model duplicate events honestly

There are two different cases: - **Recording-level duplicate:** two
files are identical or near-identical. - **Cross-sensor duplicate
capture:** two independently identified sensors captured the same
underlying event.

The second requires explicit source-event linkage and sensor provenance.
If the real dataset does not contain this information, simulate it
transparently: - choose an original audio event; - assign the same
`source_event_id` to two or more synthetic sensor observations; - apply
documented noise/gain/time-shift transformations if creating
near-duplicates; - retain the original event ID and transformation
metadata; - mark the observations as synthetic cross-sensor captures.

Do not present synthetic cross-sensor relationships as real field
observations.

------------------------------------------------------------------------

# Part E --- What metrics the simulation must produce

## E1. Essential research metrics

  ---------------------------------------------------------------------------------------------
  Metric                              Definition
  ----------------------------------- ---------------------------------------------------------
  Total candidate bytes               Sum of input audio sizes

  Transmitted bytes                   Sum of selected/transmitted audio sizes

  Byte reduction (%)                  `100 × (1 − transmitted_bytes / total_candidate_bytes)`

  Event retention (%)                 Ground-truth target events delivered / all ground-truth
                                      target events

  Species retention (%)               Ground-truth species/event classes retained, with a
                                      clearly stated counting rule

  False-removal rate                  Ground-truth important events incorrectly removed / all
                                      ground-truth important events

  Duplicate removal                   STRC duplicate classification against labeled duplicate
  precision/recall/F1                 ground truth

  BirdNET inference avoided           Number of segments not sent to BirdNET because of STRC;
                                      do not call this compute saved unless measured

  Queue delay                         Cloud receive time minus event arrival time

  End-to-end latency                  Cloud receive time minus sensor capture time

  Delivery ratio                      Events received / events scheduled for transmission

  Drop rate                           Events dropped / events entering the defined network
                                      stage
  ---------------------------------------------------------------------------------------------

Always state the denominator and unit. Keep recordings, segments,
events, files and bytes distinct.

## E2. Useful secondary metrics

-   Number of files/events selected.
-   Average and 95th-percentile latency.
-   Queue length over time.
-   Per-sensor traffic and fairness.
-   Per-species recall / macro recall.
-   Processing time per stage.
-   CPU/memory only if measured reproducibly.
-   Energy only if a defensible energy model or measurement exists.

## E3. Figures the experiment should export

1.  Forest layout with sensor and fog-node positions.
2.  Sensor-to-fog connectivity diagram or map.
3.  Event timeline / event arrival distribution.
4.  STRC distance distribution with labels and selected threshold.
5.  Confusion matrix and precision/recall/F1 for STRC.
6.  Bytes transmitted vs budget for each policy.
7.  Ecological event/species retention vs bytes transmitted --- the
    central figure.
8.  Latency / queue delay under different bandwidth conditions.
9.  Ablation comparison (STRC on/off; other modules only if valid).
10. Per-sensor traffic distribution / fairness if multi-sensor load
    balancing is claimed.

Every figure must be generated from saved experiment outputs, not
hand-drawn values.

------------------------------------------------------------------------

# Part F --- What Unity should show

The current Unity forest scene should become a **visual front end for a
reproducible experiment**, not the source of truth for scientific
metrics.

## F1. Minimum useful Unity scene objects

-   `ForestTerrain`
-   `Sensors` parent with sensor prefabs and unique IDs
-   `FogNodes` parent with fog-node prefabs and IDs
-   `CloudReceiver` marker / panel
-   `BirdEventSources` or event markers (optional)
-   `NetworkLinks` visualization (only actual configured links)
-   `SimulationManager`
-   `EventPlaybackManager`
-   `MetricsDashboard`

## F2. Visual states

Use clear, consistent visual states: - Grey: idle / no event - Blue:
event captured - Yellow: queued / waiting - Green: transmitted /
received - Red: dropped / rejected - Purple: duplicate identified

These colors are a visualization convention only; the underlying event
state must be stored explicitly.

## F3. Useful runtime controls

-   Start / pause / reset.
-   Scenario selector.
-   Sensor count.
-   Bandwidth profile.
-   Event arrival speed (visual playback only; must not change recorded
    experiment results unless configured as a simulation parameter).
-   Show/hide sensor links.
-   Show event ID, sensor ID, duplicate group, selected policy and
    decision reason.
-   Export current run ID and link to its CSV/JSON logs.

## F4. Dashboard panels

-   Input events
-   Duplicates detected
-   Unique events
-   BirdNET evaluated
-   Transmitted events
-   Dropped / held events
-   Total bytes vs transmitted bytes
-   Event retention
-   Average / p95 latency, if network timing is modeled

Do not put invented live-looking values in the UI. The dashboard must
read the actual run log or simulation result file.

------------------------------------------------------------------------

# Part G --- Implementation strategy for an urgent deadline

## G1. Recommended division of responsibility

**Python = authoritative experiment engine** - Load actual dataset
metadata and precomputed inference outputs. - Run STRC and policy
comparisons. - Simulate byte budgets, event queues, bandwidth and
latency. - Export CSV/JSON metrics and plots. - Store seeds and
configurations for reproducibility.

**Unity = visualization** - Display the forest, sensors, fog nodes and
event playback. - Read an exported event timeline / JSON run log from
Python. - Animate state changes and display metrics. - Do not duplicate
algorithm implementations in Unity unless there is a clear reason.

This separation prevents visual frame rate, Unity randomness or scene
changes from altering research numbers.

## G2. If Unity must be the only simulator

If the existing project already contains substantial working simulation
logic in Unity, Codex should inspect it before proposing a rewrite.
Implement deterministic event generation and explicit logging in C#,
export all event decisions and timestamps, and independently validate
the metric calculations with a Python script.

## G3. Minimum viable run

Before scaling to 50 sensors: 1. 5 sensors, 1 fog node, 1 cloud
receiver. 2. A small fixed set of actual audio-derived event records. 3.
One known duplicate and one known distinct event. 4. One fixed bandwidth
limit. 5. Verify exact byte accounting and event retention manually. 6.
Repeat with STRC disabled and enabled. 7. Only after the accounting is
correct, increase sensors and scenario complexity.

A correct 5-sensor experiment is more valuable than an impressive but
unverified 50-sensor animation.

------------------------------------------------------------------------

# Part H --- Validation and reproducibility requirements

Every simulation run must save: - `run_id` - timestamp - code version /
Git commit - dataset version or hash - scenario configuration - random
seed - sensor count and placement - fog-node count and association -
bandwidth and packet-loss assumptions - event list / event source IDs -
policy name and parameters - selected event IDs - transmitted bytes -
dropped/received event IDs - metric outputs

Required sanity checks: 1. With unlimited bandwidth and no filtering,
all eligible events arrive. 2. With zero bandwidth, no bytes are
delivered (unless the model explicitly defines pre-existing cached
delivery). 3. Transmitted bytes never exceed the configured budget. 4.
An exact duplicate pair has a known expected STRC relationship. 5. With
STRC disabled, STRC cannot remove events. 6. With all policies given the
full budget, all policies should be able to transmit the full candidate
set (subject to the declared policy semantics). 7. Repeating a
deterministic run with the same seed/config gives identical outputs. 8.
Random baseline results are summarized over multiple seeds. 9. No event
can be counted twice in the cloud retention metric. 10. All synthetic
observations are distinguishable from real dataset records.

------------------------------------------------------------------------

# Part I --- Scope boundaries and claims to avoid

Do not claim: - a real forest deployment; - real physical
sensor-to-sensor communication; - genuine cross-sensor deduplication
from unrelated files; - NS-3 validation when using Unity or a Python
queue model; - 50-node scalability based only on placing 50 prefabs in a
scene; - bandwidth savings based on object count or file count; -
rare-species detection from acoustic novelty alone; - network
reliability or delivery rate without explicit loss/delivery modeling; -
energy savings without an energy model or measurement.

A Unity forest scene can make the system easier to understand, but **the
research contribution comes from the controlled experiment, baselines,
ground truth and reproducible measurements**.

------------------------------------------------------------------------

# Part J --- Copy-paste prompt for Codex

You are taking over the FIDES simulation work. The current Unity
screenshot shows a forest/terrain scene with a camera, lighting, a
player/capsule object and bird-related assets. Treat it as an existing
prototype to inspect, not as proof that the sensor/network simulation is
complete.

Read `FIDES_MASTER_HANDOVER.md` and this document,
`FIDES_SIMULATION_PLAN.md`, before changing anything.

## Phase 1: inspect, do not rewrite

1.  Inspect the Unity project hierarchy, scenes, prefabs, scripts,
    components, packages and project settings.
2.  Identify what the visible objects actually are. In particular,
    determine whether the white Scene-view lines are camera/editor
    gizmos or real sensor/network links.
3.  Find existing bird movement/event scripts, sensor scripts, network
    scripts, managers, data importers and dashboards.
4.  Inspect the Python notebooks and dataset metadata. Determine which
    audio recordings and BirdNET/STRC outputs can be connected to the
    simulation.
5.  Produce `SIMULATION_CURRENT_STATE.md` with:
    -   existing scene objects and scripts;
    -   implemented behavior;
    -   placeholder/visual-only behavior;
    -   missing components;
    -   exact evidence paths;
    -   recommended minimal changes.

Do not delete assets or replace the scene.

## Phase 2: define the experiment before coding

Propose a deterministic experiment model with: - sensor IDs and
coordinates; - fog-node association; - event IDs, source recording IDs,
timestamps, file sizes and labels; - duplicate group lineage; - explicit
bandwidth budgets; - event queues and transmission outcomes; -
ground-truth event retention.

Use actual audio-derived metadata and precomputed STRC/BirdNET outputs
where possible. Clearly mark any synthetic cross-sensor observations.

The research question is whether FIDES preserves more labeled ecological
information at the same byte budget than random, confidence-only and
size-aware baselines. Do not assume FIDES wins.

## Phase 3: implement the smallest valid experiment

Start with 5 sensors, one fog node and one cloud receiver. Validate byte
accounting and event retention before scaling. Prefer Python as the
authoritative experiment engine and Unity as a visualization layer,
unless inspection shows the existing Unity implementation makes another
approach materially safer.

Run byte budgets such as 10--80%, using the same event pool for all
policies. Compare: - full transmission; - random selection over multiple
seeds; - BirdNET-confidence-only; - STRC + BirdNET; - full FIDES only if
all included components are genuinely implemented; - size-aware
baseline.

Record selected IDs, exact bytes, event/species retention, duplicate
metrics and latency if modeled.

## Phase 4: export auditable results

Create a run configuration and save: - `simulation_config.json` -
`event_log.csv` - `transmission_log.csv` - `metrics.json` - plots
generated from those outputs - a short `SIMULATION_RESULTS.md`

Every metric must be reproducible from saved logs. Include random seeds
and code version.

## Phase 5: connect Unity visualization

Only after the experiment engine works, connect Unity to exported
JSON/CSV event timelines. Visualize sensors, fog nodes, actual
configured links, event capture, duplicate detection, queues,
transmission and cloud receipt. Dashboard values must come from run
outputs, not hard-coded demo values.

## Constraints

-   Preserve existing Unity project and notebooks.
-   Do not fabricate event labels, sensor provenance, network
    measurements or results.
-   Do not claim NS-3 if it is not used.
-   Do not claim cross-sensor deduplication unless the data model
    supports it.
-   Do not implement SNS/AFC just for visual completeness.
-   Do not scale to 50 sensors until the 5-sensor sanity checks pass.
-   Prefer a small, defensible, repeatable experiment over a large
    visual demo.
-   Before broad refactoring, show the user the inspection report and
    the smallest implementation plan.

At the end, report exactly what is implemented, what was measured, what
remains assumed, and which claims the evidence supports.

------------------------------------------------------------------------

# Part K --- Suggested 24-hour work sequence

  -----------------------------------------------------------------------
  Time block              Deliverable             Stop condition
  ----------------------- ----------------------- -----------------------
  0--2 h                  Inspect Unity project,  Do not code until
                          notebooks and data;     current state is
                          file inventory          understood

  2--4 h                  Define event schema,    Stop if labels/lineage
                          ground truth and policy cannot be established;
                          semantics               document limitation

  4--8 h                  Build or validate       Exact byte accounting
                          Python                  and sanity tests pass
                          event/byte-budget       
                          experiment              

  8--12 h                 Run baselines and       Same candidate pool and
                          budget sweep            budget for all policies

  12--15 h                Generate                Every plot traceable to
                          retention-vs-bytes and  saved logs
                          ablation plots          

  15--18 h                Connect Unity playback  Visualization must
                          if feasible             reflect real run logs

  18--21 h                Audit results,          Remove unsupported
                          uncertainty,            claims
                          limitations and claims  

  21--24 h                Update paper and        Only include reproduced
                          presentation            results
  -----------------------------------------------------------------------

If the Unity integration threatens the experiment deadline, defer it. A
reproducible Python simulation and a clear architecture figure are
stronger research evidence than an unfinished visual dashboard.

------------------------------------------------------------------------

# Final principle

**The simulation is not successful because the forest looks realistic.
It is successful when it produces controlled, repeatable evidence about
how FIDES trades transmission bytes against ecological information
retained.**

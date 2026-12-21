# Alpha 11E.14 — Physical NPC interactions

The NPC yard now uses a finite ledger for five resource props and one hammer. Each item has one authoritative surface or one actor owner; pickup, carry and placement are driven by the routine controller, without changing locomotion, animation assets or the shared scene renderer. Items participate in station reservations and the resource props shuttle between the workstations and delivery benches. The hammer returns to its own workstation. Failed routes release reservations and restore held props to their last surface. Changing the benchmark mode/population resets the routine ledger.

The renderer uses the same rig's animated palm anchors and equipment GLBs rather than duplicate visual props. The hammer grip is positioned in the right palm; larger resources follow the midpoint of both palms. The action pose is blended separately from lower-body locomotion. The yard includes a carrying and completed-transfer counter.

Checks cover exclusive ownership, finite inventory, successful transfers in 11- and 44-actor simulations, bounded locomotion, all character LODs, palm grip transforms, shader compilation and benchmark controls. This is a visual interaction test, not a production economy. It does not yet implement finger articulation, contact IK, inventory persistence, or guaranteed congestion-free navigation.

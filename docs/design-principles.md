# Design principles

CoreNAS is for the person who bought a mini PC, put drives in it, and wants
their data to be safe. It is also for the person who knows what `ashift=12`
means and wants advanced controls to stay out of the way until asked.

## Product feel

CoreNAS should feel friendly, capable, and local: a user can reach a useful
result quickly, while an administrator can inspect the exact storage and service
state underneath. Prefer guided workflows, useful defaults, clear status, and
undo/recovery paths over a wall of infrastructure controls. Never trade away
truthfulness or data safety for a smoother-looking screen.

## Implementation status

These principles describe the target feature-complete pre-alpha product. The
current build is deliberately conservative: the gateway exposes live inventory
and fail-closed OpenZFS status, and the installer enforces explicit target
selection, backup acknowledgment, and a second confirmation before any disk
write. No principle below authorizes a
pool mutation or share creation before the roadmap safety gates pass.
Transitional mock UI
surfaces must be labelled and must never imply that an operation succeeded.

## 1. Explain before you ask

Every screen answers: What is this? What happens if I choose it? What happens
next? No unexplained checkboxes and no advanced toggle that silently changes a
form's meaning.

## 2. Defaults are a feature

A good default is a product decision, not a missing setting. The eventual
product may recommend a pool layout, SMB-first shared folders, snapshots, and
named application volumes, but each default must be capability-aware, reversible,
and presented with its data and resource consequences. The current read-only
slice configures none of these writes.

## 3. Never hide the ZFS

Friendly language is a translation layer, not a fiction. Show real names in a
secondary line, for example:

> **Photos** · dataset `tank/photos` · 1.2 TB

If a user later opens standard ZFS tools or migration tooling, the names should
match. CoreNAS remains the source of truth for its appliance contract.

## 4. Destructive actions are conversations

- Delete a dataset: type the dataset name.
- Wipe disks: show serial numbers and require a second confirmation.
- Remove a pool: explain shares, apps, and snapshots; require the pool name.
- Never auto-delete “unused” data.

## 5. Progress is visible

Long-running jobs get a persistent place in the UI: a jobs drawer, a toast that
links to it, and a status on the object that triggered it. “Creating pool” is
not a spinner that disappears.

## 6. Calm by default

One primary action per screen; muted colour for structure; colour for status and
action; no red unless something is wrong; short motion respecting
`prefers-reduced-motion`.

## 7. Accessible by default

Every action is keyboard reachable, focus is visible, dialogs trap and restore
focus, contrast meets WCAG AA, icon-only buttons have labels, and status is not
conveyed by colour alone.

## 8. No lock-in

Use standard protocols such as SMB, NFS, iSCSI, SSH, and rsync; export
configuration; document how to move data to another system; and require no
proprietary filesystem or agent.

## Voice

Warm, plain, and specific. Prefer “This will delete 1.2 TB of snapshots” over
“Are you sure?”. Avoid anthropomorphizing storage. A little personality is
fine; cuteness is not a substitute for clarity.

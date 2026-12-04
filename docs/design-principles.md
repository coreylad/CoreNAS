# Design principles

CoreNAS is for the person who bought a mini PC, put four drives in it, and wants their photos to be safe tonight. It is also for the person who knows what `ashift=12` means and wants the advanced controls to stay out of the way until asked.

## 1. Explain before you ask

Every screen answers three questions:

- What is this?
- What happens if I choose it?
- What happens next?

No unexplained checkboxes. No “advanced” toggle that changes the meaning of the form.

## 2. Defaults are a feature

A good default is a product decision, not a missing setting.

- One recommended pool layout per disk count.
- SMB shares on by default for a “Shared folders” flow; NFS behind “Other protocols”.
- Snapshots on a simple schedule before destructive operations.
- Apps use named volumes, not bind mounts into the host, unless the user asks.

## 3. Never hide the ZFS

Friendly language is a translation layer, not a fiction. Show the real names in a secondary line:

> **Photos** · dataset `tank/photos` · 1.2 TB

If a user later opens the TrueNAS UI or a terminal, the names should match.

## 4. Destructive actions are conversations

- Delete a dataset: type the dataset name.
- Wipe disks: show the serial numbers and require a second confirmation.
- Remove a pool: explain what happens to shares, apps, and snapshots; require the pool name.
- No auto-delete of “unused” data.

## 5. Progress is visible

Long-running jobs get a persistent place in the UI: a jobs drawer, a toast that links to it, and a status on the object that triggered it. “Creating pool” is not a spinner that disappears.

## 6. Calm by default

- One primary action per screen.
- Muted color for structure; color for status and action.
- No red unless something is actually wrong.
- Motion is short and respects `prefers-reduced-motion`.

## 7. Accessible by default

- Every action reachable by keyboard.
- Focus is visible, not removed.
- Dialogs trap focus and restore it on close.
- Contrast meets WCAG AA.
- Icon-only buttons have labels.
- Status is not conveyed by color alone.

## 8. No lock-in

- Standard protocols: SMB, NFS, iSCSI, SSH, rsync.
- Exportable configuration.
- Documented exit: how to move data to another system.
- No proprietary filesystem or agent requirement.

## Voice

Warm, plain, and specific. Prefer “This will delete 1.2 TB of snapshots” over “Are you sure?”. Avoid anthropomorphizing the storage. A little personality is fine; cuteness is not a substitute for clarity.

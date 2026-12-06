import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { createInstallerEngine, planInstallation } from './installer.mjs';

const disk = {
  id: '/dev/loop-test',
  sizeBytes: 1000000000,
  model: 'Fixture image target',
  serial: 'fixture-serial',
  wwn: 'fixture-wwn',
  transport: 'loop',
  type: 'disk',
};

test('installer plan requires exact identity, backup, and disposable target', () => {
  const plan = planInstallation({
    targetDiskId: disk.id,
    targetIdentity: { ...disk },
    backupAcknowledged: true,
    imageTargetPath: '/tmp/not-corenas',
  }, { disks: [disk] });
  assert.equal(plan.executable, false);
  assert.equal(plan.confirmationRequired, true);
  assert.equal(plan.confirmationToken, null);
  assert.ok(plan.missing.includes('disposableImageTarget'));
});

test('installer requires two-step confirmation before writing an image manifest', async () => {
  const target = await mkdtemp('/tmp/corenas-installer-');
  const audit = { events: [], record(event, details) { this.events.push({ event, details }); } };
  const engine = createInstallerEngine({ disks: [disk], audit });
  const plan = await engine.plan({
    targetDiskId: disk.id,
    targetIdentity: { ...disk },
    backupAcknowledged: true,
    imageTargetPath: target,
  });
  assert.equal(plan.missing.length, 0);
  assert.equal(plan.hostDiskWrites, false);
  await assert.rejects(() => engine.executeToImage({ planId: plan.id }), /confirmed plan/);
  assert.throws(() => engine.confirm({ planId: plan.id, confirmationToken: plan.confirmationToken, destructiveConfirmation: false }), /Second destructive confirmation/);
  const confirmation = engine.confirm({ planId: plan.id, confirmationToken: plan.confirmationToken, destructiveConfirmation: true });
  assert.equal(confirmation.executable, true);
  const result = await engine.executeToImage({ planId: plan.id });
  assert.equal(result.hostDiskWrites, false);
  const manifest = JSON.parse(await readFile(target + '/corenas-installation-manifest.json', 'utf8'));
  assert.equal(manifest.storageMutations, false);
  assert.ok(audit.events.some((entry) => entry.event === 'installer.image.written'));
  await rm(target, { recursive: true, force: true });
});

test('installer refuses identity drift and unsafe target paths', async () => {
  const target = await mkdtemp('/tmp/corenas-installer-');
  const engine = createInstallerEngine({ disks: [disk] });
  const plan = await engine.plan({
    targetDiskId: disk.id,
    targetIdentity: { ...disk, serial: 'different' },
    backupAcknowledged: true,
    imageTargetPath: target,
  });
  assert.ok(plan.missing.includes('targetIdentityMatch'));
  await rm(target, { recursive: true, force: true });
});

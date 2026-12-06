import { randomBytes, randomUUID } from 'node:crypto';
import { mkdir, writeFile } from 'node:fs/promises';
import { isAbsolute, resolve } from 'node:path';

const REQUIRED_FIELDS = ['targetDiskId', 'backupAcknowledged', 'targetIdentity'];
const UNSAFE_TARGET = 'Installer target must be an explicit disposable image directory under /tmp/corenas-*.';

function disposableImageTarget(path) {
  if (!isAbsolute(path)) return false;
  const resolved = resolve(path);
  return resolved.startsWith('/tmp/corenas-') && resolved !== '/tmp/corenas-';
}

function identityMatches(expected, actual) {
  if (!expected || !actual) return false;
  return ['id', 'serial', 'wwn', 'sizeBytes', 'model', 'transport']
    .every((field) => expected[field] === undefined || expected[field] === actual[field]);
}

export function planInstallation(input, { disks = [] } = {}) {
  const request = input && typeof input === 'object' ? input : {};
  const missing = REQUIRED_FIELDS.filter((field) => {
    if (field === 'backupAcknowledged') return request[field] !== true;
    if (field === 'targetIdentity') return !request[field] || typeof request[field] !== 'object';
    return typeof request[field] !== 'string' || request[field].trim() === '';
  });
  const target = disks.find((disk) => disk.id === request.targetDiskId);
  const identityOk = identityMatches(request.targetIdentity, target);
  if (request.targetIdentity && !identityOk) missing.push('targetIdentityMatch');
  const imageTarget = typeof request.imageTargetPath === 'string' && disposableImageTarget(request.imageTargetPath)
    ? resolve(request.imageTargetPath)
    : null;
  if (!imageTarget) missing.push('disposableImageTarget');
  const warnings = [
    'This is a dry-run plan that writes only a disposable image directory; it never opens or writes a block device.',
    'A verified backup and a second destructive confirmation are required before any future disk installer exists.',
    'Pool creation, formatting, wiping, and partitioning are disabled.',
  ];
  return {
    id: randomUUID(),
    mode: 'disposable-image-plan',
    targetKind: 'disposable-image',
    destructive: false,
    hostDiskWrites: false,
    executable: false,
    confirmationRequired: true,
    confirmationToken: missing.length === 0 ? randomBytes(18).toString('base64url') : null,
    targetDiskId: request.targetDiskId ?? null,
    targetDisk: target ?? null,
    targetIdentity: request.targetIdentity ?? null,
    imageTargetPath: imageTarget,
    missing: [...new Set(missing)],
    warnings,
    nextStep: missing.length === 0
      ? 'Call confirmInstallation with the token and an explicit destructive confirmation.'
      : 'Provide the exact current disk identity, backup acknowledgment, and a disposable image path.',
  };
}

export function createInstallerEngine({ disks = [], getDisks, audit = { record() {} } } = {}) {
  const plans = new Map();
  const confirmations = new Set();

  return Object.freeze({
    async plan(input) {
      const currentDisks = getDisks ? await getDisks() : disks;
      const plan = planInstallation(input, { disks: currentDisks });
      plans.set(plan.id, plan);
      audit.record('installer.plan.created', { planId: plan.id, targetKind: plan.targetKind, missing: plan.missing });
      return plan;
    },
    confirm({ planId, confirmationToken, destructiveConfirmation } = {}) {
      const plan = plans.get(planId);
      if (!plan) throw new Error('Installation plan not found');
      if (!plan.confirmationToken || confirmationToken !== plan.confirmationToken) throw new Error('Invalid installation confirmation token');
      if (destructiveConfirmation !== true) throw new Error('Second destructive confirmation is required');
      confirmations.add(planId);
      audit.record('installer.plan.confirmed', { planId, targetKind: plan.targetKind });
      return { planId, confirmed: true, executable: true, hostDiskWrites: false };
    },
    async executeToImage({ planId } = {}) {
      const plan = plans.get(planId);
      if (!plan || !confirmations.has(planId)) throw new Error('Installation requires a confirmed plan');
      if (!plan.imageTargetPath || !disposableImageTarget(plan.imageTargetPath)) throw new Error(UNSAFE_TARGET);
      await mkdir(plan.imageTargetPath, { recursive: true, mode: 0o700 });
      const manifest = {
        format: 'corenas-disposable-image-install-v1',
        planId: plan.id,
        targetKind: plan.targetKind,
        targetDiskIdentity: plan.targetIdentity,
        architecture: 'x86_64',
        firmware: 'uefi',
        storageMutations: false,
        hostDiskWrites: false,
        generatedAt: new Date().toISOString(),
      };
      await writeFile(resolve(plan.imageTargetPath, 'corenas-installation-manifest.json'), JSON.stringify(manifest, null, 2) + '\n', { mode: 0o600, flag: 'wx' });
      audit.record('installer.image.written', { planId: plan.id, targetKind: plan.targetKind });
      return { planId: plan.id, targetKind: plan.targetKind, written: true, hostDiskWrites: false, manifest };
    },
  });
}

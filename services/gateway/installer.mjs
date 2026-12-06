const REQUIRED_FIELDS = ['targetDiskId', 'backupAcknowledged'];

export function planInstallation(input, { disks = [] } = {}) {
  const request = input && typeof input === 'object' ? input : {};
  const missing = REQUIRED_FIELDS.filter((field) => {
    if (field === 'backupAcknowledged') return request[field] !== true;
    return typeof request[field] !== 'string' || request[field].trim() === '';
  });
  const target = disks.find((disk) => disk.id === request.targetDiskId);
  const warnings = [
    'This is a dry-run plan. No partition, format, wipe, or pool operation is available.',
    'A verified backup is required before any future installation.',
  ];
  if (!target && request.targetDiskId) {
    warnings.push('The requested disk is not present in the current read-only inventory.');
  }
  return {
    mode: 'plan-only',
    destructive: false,
    executable: false,
    targetDiskId: request.targetDiskId ?? null,
    targetDisk: target ?? null,
    missing,
    warnings,
    nextStep: missing.length === 0 && target
      ? 'Review this plan again after a disposable installer harness exists.'
      : 'Provide a known disk identity and backup acknowledgment for a non-executable plan.',
  };
}

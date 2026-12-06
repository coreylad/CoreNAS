export function createAuditLog({ limit = 100 } = {}) {
  const entries = [];
  return Object.freeze({
    record(event, details = {}) {
      entries.unshift({ id: String(Date.now()) + '-' + entries.length, at: new Date().toISOString(), event, details });
      if (entries.length > limit) entries.pop();
    },
    list() {
      return entries.slice();
    },
  });
}

export function createSafeJobRegistry() {
  const jobs = [];
  return Object.freeze({
    list() { return jobs.slice(); },
    create() {
      throw new Error('Jobs that mutate storage are disabled until the disposable safety harness is complete.');
    },
  });
}

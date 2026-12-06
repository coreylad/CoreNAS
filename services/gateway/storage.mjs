const UNSUPPORTED = 'Storage mutations are disabled until the disposable safety harness is complete.';

export function createReadOnlyStorageService({ inventory, adapter, audit }) {
  return Object.freeze({
    async getStatus() {
      const [capabilities, status, datasets] = await Promise.all([
        adapter.capabilities(),
        adapter.status(),
        adapter.datasets(),
      ]);
      audit.record('storage.status.read', { available: capabilities.available });
      return {
        backend: capabilities.available ? 'openzfs' : 'unavailable',
        mode: 'read-only',
        capabilities,
        pools: status.pools,
        datasets: datasets.datasets,
        message: status.message ?? (capabilities.available ? 'OpenZFS status is read-only.' : 'OpenZFS tools are unavailable; no success is assumed.'),
        inventory,
      };
    },
    async inspectImports(options) {
      const result = await adapter.inspectImports(options);
      audit.record('storage.imports.inspect', { scanned: result.scanned });
      return result;
    },
    async createPool() { throw new Error(UNSUPPORTED); },
    async createShare() { throw new Error(UNSUPPORTED); },
    async destroyPool() { throw new Error(UNSUPPORTED); },
  });
}

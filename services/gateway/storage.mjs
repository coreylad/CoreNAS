const UNSUPPORTED = 'Storage mutations are disabled until the disposable safety harness is complete.';

export function createReadOnlyStorageService({ inventory }) {
  return Object.freeze({
    async getStatus() {
      return {
        backend: 'unconfigured',
        mode: 'read-only',
        pools: [],
        message: 'No storage backend is enabled in this pre-alpha build.',
        inventory,
      };
    },
    async createPool() { throw new Error(UNSUPPORTED); },
    async createShare() { throw new Error(UNSUPPORTED); },
    async destroyPool() { throw new Error(UNSUPPORTED); },
  });
}

// In-memory data store stub replacing SQLAlchemy async engine for AI Studio runtime
export class InMemoryStore {
  private readonly collections = new Map<string, Map<string, unknown>>();

  collection<T = unknown>(name: string): Map<string, T> {
    let col = this.collections.get(name);
    if (!col) {
      col = new Map<string, unknown>();
      this.collections.set(name, col);
    }
    return col as Map<string, T>;
  }
}

export const db = new InMemoryStore();

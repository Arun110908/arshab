const STORAGE_KEY = "arshab_arsha_page_context_v1";

export type ArshaPageContext = Record<string, unknown>;

export function updateArshaContext(context: ArshaPageContext) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(context));
  } catch {
    // Chat remains usable if browser storage is unavailable.
  }
}

export function clearArshaContext() {
  try {
    localStorage.removeItem(STORAGE_KEY);
  } catch {
    // Ignore storage errors.
  }
}

export function getArshaContext(): ArshaPageContext | undefined {
  try {
    const value = localStorage.getItem(STORAGE_KEY);
    return value ? JSON.parse(value) as ArshaPageContext : undefined;
  } catch {
    return undefined;
  }
}

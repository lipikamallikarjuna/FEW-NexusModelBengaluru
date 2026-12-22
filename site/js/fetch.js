// Fetches a JSON file, trying again after a temporary failure: a dropped connection, a cut-off file, or a busy server (429 or 5xx).
// A file that is missing (404) fails at once. wait: pauses before each new try, in milliseconds.
export async function getJSON(url, { wait = [500, 1500, 3000] } = {}) {
  for (let n = 0; ; n++) {
    let final = false;
    try {
      const r = await fetch(url, n ? { cache: "no-cache" } : undefined);
      if (r.ok) return await r.json();
      final = r.status !== 429 && r.status < 500;
      throw new Error(`${url}: ${r.status}`);
    } catch (e) {
      if (final || n >= wait.length) throw e;
    }
    await new Promise((f) => setTimeout(f, wait[n]));
  }
}

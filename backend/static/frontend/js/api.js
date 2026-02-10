async function getData() {
  try {
    const r = await fetch("/api/status/");
    if (!r.ok) throw new Error("API error");
    return await r.json();
  } catch (e) {
    // Fallback demo data (only if backend is down)
    return {
      risk: Math.floor(Math.random() * 100),
      modified: Math.floor(Math.random() * 20),
      renamed: Math.floor(Math.random() * 10),
      proc: Math.floor(Math.random() * 4)
    };
  }
}


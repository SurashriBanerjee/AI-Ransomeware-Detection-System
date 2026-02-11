async function getData() {
  try {
    const r = await fetch("/api/status/", { headers: { Accept: "application/json" } });
    if (!r.ok) throw new Error("API error");
    return await r.json();
  } catch (e) {
    return {
      risk: 0,
      modified: 0,
      renamed: 0,
      proc: 0
    };
  }
}

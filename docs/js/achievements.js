const KEY = "nexus-defense-v1";

export function loadProgress(storage) {
  try {
    const value = JSON.parse(storage?.getItem(KEY) ?? "{}");
    return {
      best: Number.isSafeInteger(value.best) && value.best > 0 ? value.best : 0,
      achievements: Array.isArray(value.achievements)
        ? value.achievements.filter(name => typeof name === "string") : [],
    };
  } catch {
    return { best: 0, achievements: [] };
  }
}

export function recordProgress(storage, previous, mission, won) {
  const earned = [];
  if (mission.kills > 0) earned.push("First Contact");
  if (mission.kills >= 30) earned.push("Threat Hunter");
  if (won) earned.push("The Last Firewall");
  if (won && mission.modules.every(module => module.hp === 2)) earned.push("Untouched Core");
  const unlocked = earned.filter(name => !previous.achievements.includes(name));
  const progress = { best: Math.max(previous.best, mission.score), achievements: [...previous.achievements, ...unlocked] };
  try { storage?.setItem(KEY, JSON.stringify(progress)); } catch { /* Storage can be disabled. */ }
  return { progress, unlocked };
}

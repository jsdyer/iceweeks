const DAY = 86400000;
export const weeks = 22;
export function season(date) {
  const [year,month] = date.split("-").map(Number);
  return month === 12 ? year : year - 1;
}
export function weekIndex(date) {
  return Math.floor((Date.parse(date + "T00:00:00Z") - Date.UTC(season(date),11,1)) / (7 * DAY));
}
export function weekDates(year, week) {
  const start = Date.UTC(year,11,1) + 7 * week * DAY;
  const end = Math.min(start + 6 * DAY, Date.UTC(year+1,3,30));
  return [start,end].map(n=>new Date(n).toISOString().slice(0,10));
}
export function match(charts, year, week) {
  return charts.filter(c=>season(c.date)===year && weekIndex(c.date)===week);
}

// December starts a new season while February is still months away.
// Start with a real pair. Keep every missing bin accessible on the slider.
export function sharedWeeks(charts, first, second) {
  return Array.from({length:weeks}, (_,i)=>i)
    .filter(i=>match(charts,first,i).length && match(charts,second,i).length);
}
export function latestPair(charts) {
  const years = [...new Set(charts.map(c=>season(c.date)))].sort((a,b)=>b-a);
  for (const [i,first] of years.entries()) {
    for (const second of years.slice(i+1)) {
      const week = sharedWeeks(charts,first,second).at(-1);
      if (week !== undefined) return {first,second,week};
    }
  }
  return null;
}

// Minimal reproducer for kewisch/ical.js#1125 (FREQ=YEARLY with BYWEEKNO + BYMONTH + BYDAY)
// Run from a kewisch/ical.js checkout: node /path/to/repro.js
import ICAL from "./lib/ical/module.js";

const cases = [
  {
    name: "yearly_byweekno1_bymonth1_weekdays",
    dtstart: "2019-12-30T09:00:00Z",
    rrule: "FREQ=YEARLY;BYWEEKNO=1;BYMONTH=1;BYDAY=MO,TU,WE,TH,FR;COUNT=4",
    expect: ["2020-01-01", "2020-01-02", "2020-01-03", "2021-01-04"],
  },
  {
    name: "yearly_byweekno2_bymonth1_mo",
    dtstart: "2020-01-01T09:00:00Z",
    rrule: "FREQ=YEARLY;BYWEEKNO=2;BYMONTH=1;BYDAY=MO;COUNT=3",
    expect: ["2020-01-06", "2021-01-11", "2022-01-10"],
  },
  {
    name: "yearly_byweekno52_bymonth12_fr",
    dtstart: "2020-01-01T09:00:00Z",
    rrule: "FREQ=YEARLY;BYWEEKNO=52;BYMONTH=12;BYDAY=FR;COUNT=3",
    expect: ["2020-12-25", "2021-12-31", "2022-12-30"],
  },
];

let bugs = 0;
for (const c of cases) {
  const start = ICAL.Time.fromString(c.dtstart);
  const it = ICAL.Recur.fromString(c.rrule).iterator(start);
  const got = [];
  for (let i = 0; i < c.expect.length; i++) {
    const nxt = it.next();
    if (!nxt) break;
    got.push(nxt.toString().slice(0, 10));
  }
  const ok = JSON.stringify(got) === JSON.stringify(c.expect);
  console.log(`${ok ? "OK " : "BUG"}|${c.name}|got=${JSON.stringify(got)}|expect=${JSON.stringify(c.expect)}`);
  if (!ok) bugs++;
}
process.exit(bugs ? 1 : 0);

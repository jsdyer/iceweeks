import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {weekDates, season, weekIndex, match} from "../web/model.mjs";
const data = JSON.parse(readFileSync(new URL("../web/data/index.json",import.meta.url)));
test("Winter boundaries cross January and include leap years",()=>{
 assert.equal(season("2023-12-01"),2023);
 assert.equal(season("2024-02-29"),2023);
 assert.equal(weekIndex("2024-02-29"),12);
 assert.deepEqual(weekDates(2023,21),["2024-04-26","2024-04-30"]);
});
test("Every issue falls in its own selectable bin and each PDF is published",()=>{
 assert.equal(data.charts.length,data.count);
 for (const c of data.charts) {
   assert.ok(match(data.charts,season(c.date),weekIndex(c.date)).includes(c));
   assert.match(c.pdf,/^https:\/\/www\.polarview\.aq\//);
 }
 assert.deepEqual(match(data.charts,1990,1),[]);
});
import {latestPair, sharedWeeks} from "../web/model.mjs";
test("a partial winter opens on the latest common week, including week zero",()=>{
  const sample = ["2024-12-02","2024-12-09","2025-12-01","2025-12-08",
    "2026-02-16","2026-12-07","2026-12-14"].map(date=>({date}));
  assert.deepEqual(latestPair(sample), {first:2026,second:2025,week:1});
  assert.deepEqual(latestPair(sample.slice(0,-1)), {first:2026,second:2025,week:0});
  assert.deepEqual(sharedWeeks(sample,2025,2026), [0,1]);
  assert.equal(latestPair(sample.slice(-2)),null);
  assert.deepEqual(latestPair([sample[0],sample[2],sample[6]]), {first:2025,second:2024,week:0});
});
test("current index can open on two genuinely different dated charts",()=>{
  const {first,second,week} = latestPair(data.charts);
  assert.notEqual(first,second);
  assert.ok(match(data.charts,first,week).length && match(data.charts,second,week).length);
});

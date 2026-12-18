// Unit test phần Web: chạy `node --test web/tests mobile/tests`
const test = require("node:test");
const assert = require("node:assert");
const U = require("../js/utils.js");

test("nhãn trạng thái tiếng Việt", () => {
  assert.strictEqual(U.statusLabel("LATE"), "Đi muộn");
  assert.strictEqual(U.statusLabel("XYZ"), "XYZ");
  assert.strictEqual(U.statusClass("ON_TIME"), "ok");
  assert.strictEqual(U.statusClass("EARLY_LEAVE"), "warn");
});

test("định dạng ngày giờ", () => {
  assert.strictEqual(U.formatTime("2026-12-14T08:05:33"), "08:05");
  assert.strictEqual(U.formatDateVi("2026-12-14"), "14/12/2026");
  assert.strictEqual(U.isoDate(new Date(2026, 0, 5)), "2026-01-05");
});

test("escapeHtml chống XSS", () => {
  assert.strictEqual(U.escapeHtml('<img onerror="x">'), "&lt;img onerror=&quot;x&quot;&gt;");
  assert.strictEqual(U.escapeHtml(null), "");
});

test("validateEmployee", () => {
  assert.deepStrictEqual(U.validateEmployee({ code: "NV01", name: "An" }), {});
  const e = U.validateEmployee({ code: "", name: " ", email: "abc", phone: "12" });
  assert.ok(e.code && e.name && e.email && e.phone);
  assert.ok(U.validateEmployee({ code: "nv 01", name: "x" }).code);
});

test("groupByDay gộp vào/ra", () => {
  const recs = [
    { day: "2026-12-14", employee_id: 1, name: "A", code: "NV1", kind: "OUT", ts: "2026-12-14T17:05:00", status: "NORMAL_OUT", minutes_off: 0 },
    { day: "2026-12-14", employee_id: 1, name: "A", code: "NV1", kind: "IN", ts: "2026-12-14T08:20:00", status: "LATE", minutes_off: 20 },
    { day: "2026-12-13", employee_id: 1, name: "A", code: "NV1", kind: "IN", ts: "2026-12-13T07:50:00", status: "ON_TIME", minutes_off: 0 },
  ];
  const g = U.groupByDay(recs);
  assert.strictEqual(g.length, 2);
  assert.strictEqual(g[0].day, "2026-12-14");
  assert.strictEqual(g[0].in, "2026-12-14T08:20:00");
  assert.strictEqual(g[0].minutes_late, 20);
  assert.strictEqual(U.workHours(g[0].in, g[0].out), 8.8);
  assert.strictEqual(g[1].out, null);
});

test("recognitionMessage", () => {
  assert.strictEqual(U.recognitionMessage(null).tone, "err");
  assert.strictEqual(U.recognitionMessage({ reason: "no_face" }).tone, "warn");
  assert.match(U.recognitionMessage({ recognized: false, score: 0.2 }).text, /0.20/);
  const ok = U.recognitionMessage({ recognized: true, employee: { name: "An" }, attendance: { kind: "IN", ts: "2026-12-14T07:59:00", status: "ON_TIME" } });
  assert.strictEqual(ok.tone, "ok");
  assert.match(ok.text, /An – Vào 07:59/);
  const dup = U.recognitionMessage({ recognized: true, employee: { name: "An" }, attendance: { duplicate: true, ts: "2026-12-14T07:59:00" } });
  assert.strictEqual(dup.tone, "info");
});

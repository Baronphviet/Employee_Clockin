// Unit test máy trạng thái khung định vị khuôn mặt & thông báo chống giả mạo
const test = require("node:test");
const assert = require("node:assert");
const G = require("../js/kiosk_guide.js");
const U = require("../js/utils.js");

test("stepState trả về đúng phase và hướng dẫn", () => {
  const idle = G.stepState("IDLE");
  assert.strictEqual(idle.stageClass, "state-idle");
  assert.strictEqual(idle.activeStep, "align");

  const ch = G.stepState("CHALLENGE", "Quay nhẹ đầu sang TRÁI");
  assert.strictEqual(ch.stageClass, "state-challenge");
  assert.strictEqual(ch.activeStep, "challenge");
  assert.match(ch.hudText, /TRÁI/);
});

test("guideStateFromResponse phân biệt spoof / liveness / ok / no_face", () => {
  const sp = G.guideStateFromResponse({ recognized: false, reason: "spoof_suspected" });
  assert.strictEqual(sp.stageClass, "state-spoof");
  assert.strictEqual(sp.tone, "err");

  const lf = G.guideStateFromResponse({
    recognized: false,
    reason: "liveness_failed",
    liveness: { active: { reason: "static_image" } },
  });
  assert.strictEqual(lf.stageClass, "state-spoof");
  assert.match(lf.hudText, /chuyển động/);

  const nf = G.guideStateFromResponse({ recognized: false, reason: "no_face" });
  assert.strictEqual(nf.stageClass, "state-align");

  const ok = G.guideStateFromResponse({ recognized: true, employee: { name: "An" } });
  assert.strictEqual(ok.stageClass, "state-ok");
  assert.strictEqual(ok.activeStep, "done");
});

test("recognitionMessage hỗ trợ các mã lỗi Liveness", () => {
  assert.strictEqual(U.recognitionMessage({ recognized: false, reason: "spoof_suspected" }).tone, "err");
  assert.match(U.recognitionMessage({ recognized: false, reason: "spoof_suspected" }).text, /giả mạo/);
  assert.strictEqual(U.recognitionMessage({ recognized: false, reason: "liveness_failed" }).tone, "err");
  assert.strictEqual(U.recognitionMessage({ recognized: false, reason: "cooldown_spoof", retry_after: 4 }).tone, "err");
  assert.strictEqual(U.recognitionMessage({ recognized: false, reason: "challenge_required" }).tone, "warn");
  assert.strictEqual(U.recognitionMessage({ recognized: false, reason: "challenge_expired" }).tone, "warn");
});

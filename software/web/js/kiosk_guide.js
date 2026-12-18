/* Máy trạng thái thuần (không DOM) cho khung định vị khuôn mặt & hướng dẫn chấm công. */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.FAKioskGuide = factory();
})(typeof self !== "undefined" ? self : this, function () {
  const PHASES = {
    IDLE: {
      stageClass: "state-idle",
      hudText: "Bật camera để bắt đầu nhận diện khuôn mặt",
      activeStep: "align",
      tone: "info",
    },
    ALIGNING: {
      stageClass: "state-align",
      hudText: "Bước 1/2: Đưa khuôn mặt vào chính giữa khung oval và giữ yên",
      activeStep: "align",
      tone: "info",
    },
    VERIFYING: {
      stageClass: "state-challenge",
      hudText: "Đang kiểm tra dữ liệu sinh trắc học và chống giả mạo...",
      activeStep: "challenge",
      tone: "info",
    },
  };

  function stepState(phase, instruction) {
    if (phase === "CHALLENGE") {
      return {
        stageClass: "state-challenge",
        hudText: "Bước 2/2: " + (instruction || "Quay nhẹ đầu sang trái hoặc phải"),
        activeStep: "challenge",
        tone: "info",
      };
    }
    return PHASES[phase] || PHASES.IDLE;
  }

  function guideStateFromResponse(res) {
    if (!res) {
      return {
        stageClass: "state-spoof",
        hudText: "Mất kết nối máy chủ nhận diện",
        activeStep: "align",
        tone: "err",
      };
    }
    if (res.reason === "no_face") {
      return {
        stageClass: "state-align",
        hudText: "Chưa thấy khuôn mặt — hãy đưa mặt vào giữa khung oval",
        activeStep: "align",
        tone: "warn",
      };
    }
    if (res.reason === "spoof_suspected") {
      return {
        stageClass: "state-spoof",
        hudText: "Cảnh báo: Phát hiện nghi vấn giả mạo khuôn mặt (ảnh/màn hình)",
        activeStep: "challenge",
        tone: "err",
      };
    }
    if (res.reason === "cooldown_spoof") {
      return {
        stageClass: "state-spoof",
        hudText: `Tạm khoá ${res.retry_after || 5} giây do nghi vấn giả mạo liên tiếp`,
        activeStep: "challenge",
        tone: "err",
      };
    }
    if (res.reason === "liveness_failed" || res.reason === "challenge_expired" || res.reason === "challenge_required") {
      const actReason = res.liveness && res.liveness.active && res.liveness.active.reason;
      const hintMap = {
        static_image: "Chưa thấy chuyển động đầu thật — vui lòng xoay nhẹ đầu",
        wrong_direction: "Chưa đúng hướng yêu cầu — thử lại theo mũi tên hướng dẫn",
        person_changed: "Khuôn mặt thay đổi giữa 2 bước — vui lòng thử lại",
        not_facing_front: "Bước 1 cần nhìn thẳng vào khung trước khi quay đầu",
      };
      return {
        stageClass: "state-spoof",
        hudText: hintMap[actReason] || "Xác thực người thật chưa đạt — hãy giữ mặt trong khung và thử lại",
        activeStep: "challenge",
        tone: "err",
      };
    }
    if (res.not_you) {
      return {
        stageClass: "state-spoof",
        hudText: "Khuôn mặt không khớp tài khoản đang đăng nhập",
        activeStep: "challenge",
        tone: "err",
      };
    }
    if (!res.recognized) {
      const hints = (res.framing && res.framing.hints) || [];
      return {
        stageClass: "state-align",
        hudText: hints[0] || "Không nhận ra nhân viên — kiểm tra lại đăng ký khuôn mặt",
        activeStep: "align",
        tone: "err",
      };
    }
    const att = res.attendance || {};
    if (att.reason === "outside_shift_window") {
      return {
        stageClass: "state-spoof",
        hudText: "Ngoài giờ ca làm — chỉ nhận trước ca 30 phút đến hết ca",
        activeStep: "done",
        tone: "err",
      };
    }
    if (att.reason === "too_early_out") {
      return {
        stageClass: "state-align",
        hudText: `Đang trong ca — chưa đến giờ chấm ra (${att.shift_end || "hết ca"})`,
        activeStep: "done",
        tone: "warn",
      };
    }
    if (att.reason === "in_cooldown_20m") {
      return {
        stageClass: "state-ok",
        hudText: `Đã chấm vào ca — bỏ qua quét lặp 20 phút (còn ${att.remaining_min || 20}p)`,
        activeStep: "done",
        tone: "info",
      };
    }
    if (att.reason === "already_checked_out") {
      return {
        stageClass: "state-ok",
        hudText: "Đã hoàn tất chấm vào/ra cho ca làm này",
        activeStep: "done",
        tone: "info",
      };
    }
    return {
      stageClass: "state-ok",
      hudText: "Xác thực thành công: " + ((res.employee && res.employee.name) || "Nhân viên"),
      activeStep: "done",
      tone: "ok",
    };
  }

  return { stepState, guideStateFromResponse };
});

# Design System: FaceAttend-IoT (Industrial Biometric Terminal)

Hệ thống thiết kế chuẩn hóa cho giao diện **Web Quản trị**, **Mobile PWA** và **Desktop Kiosk**, hỗ trợ đầy đủ 2 chế độ **Industrial Light** (mặc định) và **Industrial Dark**.

## 1. Bảng màu (Color Tokens)

### Industrial Light (`:root`)
- `--bg`: `#F1F5F9` (Nền không gian làm việc)
- `--panel`: `#FFFFFF` (Thẻ nội dung, bảng, modal)
- `--panel-2`: `#F8FAFC` (Header bảng, vùng phụ)
- `--ink`: `#0F172A` (Chữ chính, tương phản > 14:1)
- `--muted`: `#475569` (Chữ phụ, nhãn cột)
- `--line`: `#CBD5E1` (Viền sắc nét 1px)
- `--sidebar`: `#0F172A` (Sidebar cố định đậm chất thiết bị công nghiệp)
- `--sidebar-hover`: `#1E293B`
- `--sidebar-active`: `#0F766E`
- `--brand`: `#0F766E` (Teal công nghiệp)
- `--ok`: `#059669` / `--ok-bg`: `#ECFDF5`
- `--warn`: `#D97706` / `--warn-bg`: `#FFFBEB`
- `--err`: `#DC2626` / `--err-bg`: `#FEF2F2`
- `--info`: `#2563EB` / `--info-bg`: `#EFF6FF`

### Industrial Dark (`[data-theme="dark"]`)
- `--bg`: `#0B1120`
- `--panel`: `#111827`
- `--panel-2`: `#1E293B`
- `--ink`: `#F8FAFC`
- `--muted`: `#94A3B8`
- `--line`: `#334155`
- `--sidebar`: `#060B16`
- `--sidebar-hover`: `#162033`
- `--sidebar-active`: `#0F766E`
- `--brand`: `#14B8A6`
- `--ok`: `#10B981` / `--ok-bg`: `rgba(16, 185, 129, 0.14)`
- `--warn`: `#F59E0B` / `--warn-bg`: `rgba(245, 158, 11, 0.14)`
- `--err`: `#F87171` / `--err-bg`: `rgba(248, 113, 113, 0.14)`
- `--info`: `#60A5FA` / `--info-bg`: `rgba(96, 165, 250, 0.14)`

## 2. Typography
- **UI**: `"Fira Sans", system-ui, -apple-system, "Segoe UI", Roboto, sans-serif`
- **Technical / Telemetry / Numeric**: `"Fira Code", ui-monospace, Consolas, monospace` (`font-variant-numeric: tabular-nums`)

## 3. Trạng thái Khung định vị Khuôn mặt (Face Alignment Frame)
- `.state-idle`: Viền trắng mờ `rgba(248, 250, 252, 0.55)` — Đang chờ khuôn mặt.
- `.state-align`: Viền vàng hổ phách `#F59E0B` — Căn chỉnh khuôn mặt vào giữa khung oval.
- `.state-challenge`: Viền xanh dương `#3B82F6` — Đang thực hiện thử thách quay nhẹ đầu trái/phải.
- `.state-ok`: Viền xanh lá `#10B981` — Xác thực người thật & chấm công thành công.
- `.state-spoof`: Viền đỏ `#EF4444` — Phát hiện nghi vấn giả mạo hoặc không vượt qua thử thách.

## 4. Quy chuẩn thành phần
- Không dùng emoji làm icon giao diện; sử dụng bộ SVG nét 1.75px đồng bộ.
- Mọi phần tử tương tác (`button`, `a`, `td.cell`, `input`, `select`) có trạng thái `:focus-visible` rõ ràng và `cursor: pointer` khi có thể bấm.
- Mọi component (`input`, `select`, `dialog`, `table`, `toast`) bắt buộc sử dụng CSS variables để chuyển Light/Dark không vỡ màu.

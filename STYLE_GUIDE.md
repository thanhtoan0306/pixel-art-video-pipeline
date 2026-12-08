# Art Style Guide — Isometric & Side-view 16-bit / 32-bit Pixel Art

![Style Reference](STYLE_REFERENCE.png)

## 1. Định danh phong cách
- **Phong cách chính:** **Pixel Art (16-bit / 32-bit Retro Game Sprite)** — lấy cảm hứng từ đồ họa game chiến thuật / mô phỏng indie hiện đại (*Into the Breach*, *FTL*, *Starbound*, *GBA/SNES*).
- **Góc nhìn (Perspective):**
  - **Isometric 2.5D (tỷ lệ 2:1):** Dùng cho các vật thể có khối rõ ràng (vệ tinh, tàu đáp, tủ máy, USB, SSD, MicroSD).
  - **Orthographic / Side-view:** Dùng cho công trình đứng hoặc sơ đồ kỹ thuật (tháp phóng tên lửa, biểu đồ lớp 3D NAND).

## 2. Đặc trưng kỹ thuật cốt lõi
1. **Clean Dark Outlines:** Viền ngoài 1px màu xanh navy cực đậm (`#0C1026`), không mờ nhòe (zero anti-aliasing blur), giúp tách khối sắc nét trên cả nền sáng lẫn nền tối.
2. **Cel-shaded Pixel Clusters:** Đổ bóng theo mảng màu rõ rệt (mặt trên sáng nhất, mặt trái trung tính, mặt phải tối) thay vì gradient mượt.
3. **High-Contrast Limited Palette:** Bảng màu giới hạn nhưng độ tương phản cao, kết hợp vật liệu kim loại lạnh với điểm nhấn cam/cyan rực rỡ.
4. **Nearest-Neighbor Scaling:** Khi phóng to hoặc render lên HTML5 Canvas luôn đặt `imageSmoothingEnabled = false` và `image-rendering: pixelated`.

## 3. Bảng màu chuẩn (Reference Palette)

| Vai trò | Mã Hex | Ứng dụng |
| :--- | :---: | :--- |
| **Viền tối (Outline)** | `#0C1026` | Viền ngoài 1px và khe rãnh sâu |
| **Xanh Navy đậm** | `#121E44` / `#1C3470` | Mặt bóng tối, thân tàu, vỏ thiết bị |
| **Xanh Cobalt trung** | `#2C56A8` / `#4C80D4` | Tấm pin mặt trời, mảng thân chính |
| **Xám thép (Steel)** | `#444E66` → `#A8B4CC` → `#DCE4F2` | Kết cấu kim loại, khung tháp, đầu cắm USB |
| **Điểm nhấn Cam** | `#EB721A` / `#FFA440` | Lan can, vòng đáp, dải nhận diện nổi bật |
| **Điểm nhấn Cyan phát sáng** | `#2AE0F8` / `#B0FCFF` | Đèn LED, khí quyển, tia laser, dữ liệu |

## 4. Prompt mẫu để tạo thêm Sprite bằng ImageGen

```text
Generate a single centered game asset sprite: <MÔ TẢ VẬT THỂ>.
Art style: crisp 16-bit / 32-bit isometric pixel art game sprite, clean dark navy-black pixel outlines (#0C1026), limited high-contrast retro sci-fi palette (cool steel gray, deep cobalt blue, bright orange accents, glowing cyan indicator lights), cel-shaded pixel clusters, zero anti-aliasing blur, centered with generous padding on a pure solid flat white (#FFFFFF) background. No text, no ground shadow, no borders.
```

> **Mẹo tách nền:** Tạo trên nền trắng phẳng `#FFFFFF`, sau đó chạy flood-fill từ 4 góc (xem hàm `process_usb_sprite()` trong `build_sprites.py`) để xuất PNG trong suốt mà không làm mất các điểm sáng màu trắng bên trong vật thể.

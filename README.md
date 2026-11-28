# UniCompare

So sánh thông tin đầu vào của các trường đại học nước ngoài.
Python + Tkinter + MongoDB (Atlas).

## Trạng thái

Repo mới có cây thư mục rỗng. P3 sẽ tạo Pull Request khung đầu tiên (khung dự án,
bản tạm của mọi hàm, dữ liệu mẫu, hướng dẫn cài đặt và chạy) và README này sẽ được
cập nhật sau khi PR đó được merge.

Yêu cầu chi tiết và phân công nằm trong thư mục `docs/`.

## Cấu trúc thư mục và chủ file

```
UniCompare/
├── data/                        P3  bộ dữ liệu gốc (seed_universities.json)
├── scripts/                     P3  seed.py; try_p3.py (P3), try_p4.py (P4)
├── docs/                        bản vẽ draw.io, file phân công, data-dictionary.md (P3)
└── app/
    ├── repositories/            P3
    ├── services/                P3 (auth, search, detail); P4 (compare, admin, chatbot)
    └── views/                   P1 (auth, search, detail, components/common, topbar)
        └── components/          P2 (compare, chatbot, admin)
```

## Quy tắc làm việc

- Làm theo file phân công trong `docs/`. Mỗi file có đúng một chủ, không sửa file của người khác.
- Mỗi người một nhánh riêng:
  - P1: `p1-fe-nen-auth-search-detail`
  - P2: `p2-fe-compare-chatbot-admin`
  - P3: `p3-be-nen-du-lieu-auth`
  - P4: `p4-be-compare-admin-chatbot`
- `git pull origin main` trước khi push. Xong thì tạo Pull Request, **đợi trưởng nhóm xác nhận rồi mới merge**, không tự merge.
- Không commit `.env`, chuỗi kết nối Atlas, mật khẩu.

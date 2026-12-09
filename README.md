# UniCompare

So sánh thông tin đầu vào của các trường đại học nước ngoài.
Python + Tkinter + MongoDB (Atlas).

## Cài đặt và chạy

1. Cài Python 3.10 trở lên.
2. Cài thư viện: `pip install -r requirements.txt`
3. Copy `.env.example` thành `.env` rồi điền `MONGO_URI` (chuỗi kết nối Atlas của nhóm),
   `MONGO_DB_NAME`, `ADMIN_EMAIL`, `ADMIN_PASSWORD` (6–50 ký tự).
4. Nạp dữ liệu mẫu (chỉ P3 chạy trên database chung): `python scripts/seed.py`
5. Chạy ứng dụng: `python main.py`

Kiểm thử service: `python scripts/try_p3.py`, `python scripts/try_p4.py`
(đặt `MONGO_DB_NAME` riêng, ví dụ `unicompare_p3`, `unicompare_p4`).

Tài khoản quản trị là `ADMIN_EMAIL` / `ADMIN_PASSWORD` trong `.env`.
Người dùng thường tự đăng ký trên màn Đăng ký.

## Lưu ý về dữ liệu

Số liệu trong `data/seed_universities.json` là dữ liệu mẫu. Melbourne, Toronto, Tokyo theo
bản vẽ; NUS và ETH Zurich là số minh họa, không phải số liệu tuyển sinh chính thức.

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

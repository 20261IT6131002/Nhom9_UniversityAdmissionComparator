
# UniCompare - Data Dictionary

## 1. Tổng quan Database

Database: `unicompare`

Collections:
- `users`: Lưu thông tin tài khoản người dùng.
- `universities`: Lưu thông tin trường đại học và điều kiện tuyển sinh.

Tên database được cấu hình thông qua biến `MONGO_DB_NAME` trong file `.env`.

---

## 2. Collection: users

Lưu thông tin tài khoản, đăng nhập và bảo mật.

| Field | MongoDB Type | Example | Description | Constraint |
|---|---|---|---|---|
| _id | ObjectId | ObjectId(...) | ID tài khoản | Primary identifier |
| username | String | Tạ Phương Anh | Tên đăng nhập | Bắt buộc, 2-100 ký tự |
| email | String | a@gmail.com | Email người dùng | Bắt buộc, lowercase, unique |
| password_hash | String | ... | Mật khẩu đã băm | Không lưu mật khẩu thô |
| salt | String | ... | Salt của mật khẩu | Sinh ngẫu nhiên |
| security_question | String | Món ăn yêu thích nhất của bạn là gì? | Câu hỏi bảo mật | Bắt buộc |
| security_answer_hash | String | ... | Câu trả lời đã băm | Không lưu đáp án thô |
| security_answer_salt | String | ... | Salt câu trả lời | Sinh ngẫu nhiên |
| role | String | user | Vai trò tài khoản | user hoặc admin |
| created_at | Date | ISODate(...) | Thời gian tạo tài khoản | Tự động ghi nhận |

### Ràng buộc

- Email không phân biệt chữ hoa và chữ thường.
- Email không được trùng lặp.
- Tên đăng nhập phải được trim khoảng trắng đầu và cuối.
- Mật khẩu đầu vào từ 6-50 ký tự.
- Mật khẩu và câu trả lời bảo mật được băm bằng PBKDF2-HMAC.
- Không lưu mật khẩu hoặc câu trả lời bảo mật dưới dạng văn bản thuần.

### Index

- Unique index trên `email`.

---

## 3. Collection: universities

Lưu thông tin trường đại học và dữ liệu tuyển sinh.

### 3.1. Thông tin tổng quan

| Field | MongoDB Type | Example | Description |
|---|---|---|---|
| _id | String | university-of-melbourne | Slug định danh trường |
| name | String | University of Melbourne | Tên trường |
| short | String | UM | Tên viết tắt |
| aliases | Array[String] | ["Melbourne", "Unimelb"] | Tên gọi khác |
| country | String | Úc | Quốc gia |
| location | String | Melbourne, Victoria, Úc | Địa điểm |
| type | String | Đại học Công lập | Loại hình |
| qs_rank | Number | 13 | Xếp hạng QS |
| website | String | unimelb.edu.au | Website trường |
| image_url | String | https://example.com/image.jpg | Đường dẫn ảnh |
| founded | Number | 1853 | Năm thành lập |
| students | Number | 54000 | Quy mô sinh viên |
| acceptance_rate | Number | 70.0 | Tỷ lệ chấp nhận (%) |
| overview | String | Giới thiệu về trường | Tổng quan trường |
| currency | String | USD | Đơn vị tiền tệ |

### 3.2. Thông tin tuyển sinh chung (general)

| Field | MongoDB Type | Example | Description |
|---|---|---|---|
| gpa_min | Number | 3.4 | GPA tối thiểu |
| ielts_min | Number | 6.5 | IELTS tối thiểu |
| ielts_note | String | Không kỹ năng dưới 6.0 | Ghi chú IELTS |
| sat_min | Number / Null | 1320 | SAT tối thiểu |
| sat_note | String | Khuyến nghị | Ghi chú SAT |
| avg_tuition | Number | 34000 | Học phí trung bình |
| deadline | String | 31/10 (Kỳ tháng 2) | Hạn nộp hồ sơ |
| required_docs | String | Học bạ, IELTS, SOP, Hộ chiếu | Hồ sơ yêu cầu |

### 3.3. Danh sách ngành (majors)

`majors` là một Array chứa các Object, mỗi Object đại diện cho một ngành đào tạo.

| Field | MongoDB Type | Example | Description |
|---|---|---|---|
| name | String | Khoa học Máy tính & CNTT | Tên ngành |
| faculty | String | Faculty of Engineering | Khoa |
| gpa_min | Number | 3.5 | GPA tối thiểu |
| ielts_min | Number | 6.5 | IELTS tối thiểu |
| ielts_note | String | | Ghi chú IELTS |
| sat_min | Number / Null | 1350 | SAT tối thiểu |
| sat_note | String | | Ghi chú SAT |
| tuition_per_year | Number | 35500 | Học phí mỗi năm |

---

## 4. Quy tắc dữ liệu

1. Tên ngành phải được viết thống nhất giữa các trường để hỗ trợ chức năng so sánh.
2. Trường không yêu cầu SAT thì `sat_min` được lưu là `null`.
3. Các trường dữ liệu số phải lưu dưới dạng Number, không lưu dạng String.
4. Email người dùng được chuyển thành chữ thường trước khi lưu.
5. `_id` của trường đại học sử dụng slug duy nhất.
6. `aliases` hỗ trợ tìm kiếm theo tên viết tắt và tên gọi khác.
7. Dữ liệu mẫu chỉ phục vụ học tập và kiểm thử, không phải thông tin tuyển sinh chính thức.

---

## 5. Ví dụ cấu trúc dữ liệu

### users

```json
{
  "username": "Ta Phuong Anh",
  "email": "a@gmail.com",
  "password_hash": "...",
  "salt": "...",
  "security_question": "Mon an yeu thich nhat cua ban la gi?",
  "security_answer_hash": "...",
  "security_answer_salt": "...",
  "role": "user",
  "created_at": "ISODate(...)"
}
```

### universities

```json
{
  "_id": "university-of-melbourne",
  "name": "University of Melbourne",
  "short": "UM",
  "aliases": ["Melbourne", "Unimelb"],
  "country": "Úc",
  "location": "Melbourne, Victoria, Úc",
  "type": "Đại học Công lập",
  "qs_rank": 13,
  "website": "unimelb.edu.au",
  "founded": 1853,
  "students": 54000,
  "acceptance_rate": 70.0,
  "currency": "USD",
  "general": {
    "gpa_min": 3.4,
    "ielts_min": 6.5,
    "ielts_note": "Không kỹ năng dưới 6.0",
    "sat_min": 1320,
    "sat_note": "Khuyến nghị",
    "avg_tuition": 34000,
    "deadline": "31/10 (Kỳ tháng 2)",
    "required_docs": "Học bạ, IELTS, SOP, Hộ chiếu"
  },
  "majors": [
    {
      "name": "Khoa học Máy tính & CNTT",
      "faculty": "",
      "gpa_min": 3.5,
      "ielts_min": 6.5,
      "ielts_note": "",
      "sat_min": 1350,
      "sat_note": "",
      "tuition_per_year": 35500
    }
  ]
}
```

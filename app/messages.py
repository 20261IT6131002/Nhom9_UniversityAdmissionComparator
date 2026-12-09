
LOGIN_SUCCESS = "Đăng nhập thành công!"
LOGOUT_SUCCESS = "Bạn đã đăng xuất khỏi hệ thống."

DETAIL_MAJOR_NOT_FOUND = "Không tìm thấy ngành '{keyword}' tại trường này."

COMPARE_ADDED = "Đã thêm {name} vào danh sách so sánh ({count}/3)."

ADMIN_NO_CHANGES = "Không có thay đổi nào được ghi nhận."


# AUTHENTICATION
AUTH_VALIDATION_FAILED = "Vui lòng kiểm tra lại thông tin."
DATABASE_UNAVAILABLE = "Không thể kết nối cơ sở dữ liệu. Vui lòng thử lại."

REGISTER_SUCCESS = "Đăng ký tài khoản thành công!"
LOGIN_INVALID_CREDENTIALS = "Email hoặc mật khẩu không chính xác. Vui lòng kiểm tra lại."
RESET_PASSWORD_SUCCESS = "Xác thực thành công! Mật khẩu của bạn đã được đặt lại."

USERNAME_REQUIRED = "Vui lòng nhập tên đăng nhập."
USERNAME_LENGTH = "Tên đăng nhập phải có từ 2 đến 100 ký tự."

EMAIL_REQUIRED = "Vui lòng nhập địa chỉ Email."
EMAIL_INVALID = "Email không đúng định dạng (VD: ten@gmail.com)."
REGISTER_EMAIL_EXISTS = "Email này đã được đăng ký. Vui lòng dùng Email khác hoặc đăng nhập."

PASSWORD_REQUIRED = "Vui lòng nhập mật khẩu."
PASSWORD_LENGTH = "Mật khẩu phải có từ 6 đến 50 ký tự."
CONFIRM_REQUIRED = "Vui lòng nhập lại mật khẩu để xác nhận."
PASSWORD_MISMATCH = "Mật khẩu nhập lại không khớp."

SECURITY_QUESTION_REQUIRED = "Vui lòng chọn một câu hỏi bảo mật."
SECURITY_ANSWER_REQUIRED = "Vui lòng nhập câu trả lời bảo mật để dùng khi khôi phục mật khẩu."
SECURITY_ANSWER_TOO_LONG = "Câu trả lời bảo mật không được vượt quá 255 ký tự."

FORGOT_EMAIL_REQUIRED = "Vui lòng nhập Email đã đăng ký."
FORGOT_EMAIL_INVALID = "Định dạng Email không hợp lệ."
FORGOT_EMAIL_NOT_FOUND = "Không tìm thấy tài khoản nào gắn với Email này."

RESET_ANSWER_REQUIRED = "Vui lòng nhập câu trả lời bảo mật."
RESET_ANSWER_INVALID = "Câu trả lời bảo mật không chính xác. Vui lòng kiểm tra lại."

NEW_PASSWORD_REQUIRED = "Vui lòng nhập mật khẩu mới."
NEW_PASSWORD_LENGTH = "Mật khẩu mới phải có từ 6 đến 50 ký tự."
NEW_PASSWORD_SAME = "Mật khẩu mới không được trùng với mật khẩu hiện tại."
NEW_PASSWORD_CONFIRM_REQUIRED = "Vui lòng xác nhận lại mật khẩu mới."
NEW_PASSWORD_CONFIRM_MISMATCH = "Mật khẩu xác nhận không khớp."

RESET_UPDATE_FAILED = "Không thể cập nhật mật khẩu. Vui lòng thử lại."


SEARCH_EMPTY_KEYWORD = "Vui lòng nhập tên trường, quốc gia hoặc ngành học để tìm kiếm."
SEARCH_INVALID_KEYWORD = "Từ khóa tìm kiếm chứa ký tự không hợp lệ."
SEARCH_NO_RESULTS = "Không tìm thấy kết quả phù hợp cho '{keyword}'. Hãy thử từ khóa khác hoặc chọn gợi ý nhanh bên dưới."
SEARCH_FOUND = "Tìm thấy {count} trường phù hợp với '{keyword}'."

# ===== SO SÁNH (P4 đề xuất, chữ lấy theo bản vẽ) =====
# Đã có sẵn ở trên, KHÔNG thêm lại: COMPARE_ADDED, ADMIN_NO_CHANGES, DATABASE_UNAVAILABLE

COMPARE_NEED_MORE = "Vui lòng chọn ít nhất 2 trường (tối đa 3 trường) để bắt đầu so sánh và xem biểu đồ."
COMPARE_DUPLICATE = "{name} đã có trong danh sách so sánh."
COMPARE_FULL = "Chỉ có thể so sánh tối đa 3 trường cùng lúc. Vui lòng xóa bớt trường trong mục So sánh."
COMPARE_LIMIT_REACHED = "Danh sách so sánh đã đạt giới hạn tối đa 3 trường."
COMPARE_REMOVED = "Đã xóa {name} khỏi danh sách so sánh."
COMPARE_CLEARED = "Đã xóa toàn bộ danh sách so sánh."
COMPARE_NOT_FOUND = "Không tìm thấy trường này."

COMPARE_NOT_OFFERED = "Không đào tạo"
COMPARE_NOT_OFFERED_NOTE = "{name} không đào tạo ngành này."
COMPARE_NO_DATA_NOTE = "{name} chưa có dữ liệu cho tiêu chí này."

COMPARE_CHART_TITLE_GPA = "So sánh GPA tối thiểu (thang 4.0) - Ngành {major}"
COMPARE_CHART_TITLE_IELTS = "So sánh IELTS tối thiểu - Ngành {major}"
COMPARE_CHART_TITLE_TUITION = "So sánh học phí / năm (USD) - Ngành {major}"

COMPARE_COMMENT_GPA = "{names} có mức yêu cầu GPA dễ tiếp cận nhất ({value}/4.0) cho ngành {major}."
COMPARE_COMMENT_IELTS = "{names} có mức yêu cầu IELTS dễ tiếp cận nhất ({value}) cho ngành {major}."
COMPARE_COMMENT_TUITION = "{names} có học phí thấp nhất ({value}/năm) cho ngành {major}."


# ===== ADMIN (P4 đề xuất) =====
# Chữ lấy đúng bảng thông báo Admin của bản vẽ, trừ 2 dòng ADMIN_CREATED, ADMIN_DELETED (tự soạn theo khuôn ADMIN_UPDATED).

ADMIN_EMPTY_LIST = "Chưa có dữ liệu trường đại học nào. Bấm '+ Thêm trường mới' để bắt đầu."
ADMIN_SEARCH_EMPTY = "Không tìm thấy trường nào phù hợp với từ khóa '{keyword}'."
ADMIN_NOT_FOUND = "Không tìm thấy trường này."

ADMIN_FIELD_REQUIRED = "Vui lòng nhập {field}."
ADMIN_FORM_INVALID = "Vui lòng điền đầy đủ và đúng định dạng các thông tin bắt buộc."
ADMIN_NAME_EXISTS_CREATE = "Trường đại học này đã tồn tại trong hệ thống."
ADMIN_NAME_EXISTS_UPDATE = "Tên trường mới đã trùng với một trường khác trong hệ thống."
ADMIN_URL_INVALID = "Đường dẫn URL không hợp lệ (phải bắt đầu bằng http:// hoặc https://)."
ADMIN_NUMBER_INVALID = "Giá trị nhập vào không hợp lệ (VD: GPA tối đa 4.0, Tỷ lệ 0–100%)."
ADMIN_MAJOR_NAME_REQUIRED = "Vui lòng nhập đầy đủ Tên ngành cho các mục đã thêm (hoặc xóa mục trống)."
ADMIN_MAJOR_MIN = "Cần ít nhất 1 ngành đào tạo."

ADMIN_UPDATED = "Đã cập nhật thông tin trường {name} thành công!"
ADMIN_CREATED = "Đã thêm trường {name} thành công!"
ADMIN_DELETED = "Đã xóa trường {name} thành công!"


# ===== CHATBOT (P4 TỰ SOẠN - bản vẽ chỉ có màn hình và 5 câu mẫu, chưa có bảng thông báo) =====
# Riêng CHATBOT_GREETING và 5 câu mẫu (nằm trong code) lấy đúng bản vẽ. Nhóm duyệt các chữ còn lại.

CHATBOT_GREETING = (
    "Xin chào! Mình là UniCompare AI. Bạn hãy cho mình biết GPA (thang 4.0), IELTS, "
    "ngành học hoặc ngân sách/năm (VD: \"GPA 3.6, IELTS 7.0, ngành CNTT, ngân sách 40000 USD\") "
    "để mình phân tích và gợi ý trường phù hợp nhất nhé!"
)
CHATBOT_EMPTY = "Bạn chưa nhập nội dung. Hãy gõ câu hỏi hoặc cho mình biết GPA, IELTS, ngành học và ngân sách/năm nhé!"
CHATBOT_TOO_LONG = "Tin nhắn hơi dài so với khả năng xử lý của mình. Bạn vui lòng gửi ngắn gọn hơn (dưới {limit} ký tự) nhé!"
CHATBOT_OFF_TOPIC = (
    "Mình chỉ hỗ trợ tư vấn tuyển sinh các trường đại học trong hệ thống UniCompare nên chưa trả lời được câu hỏi này. "
    "Bạn có thể hỏi về điều kiện đầu vào, học phí, hạn nộp hồ sơ của một trường, "
    "hoặc cho mình biết GPA, IELTS, ngành học và ngân sách/năm để mình gợi ý trường nhé!"
)
CHATBOT_ASK_PROFILE = "Bạn cho mình biết GPA (thang 4.0), IELTS, ngành học hoặc ngân sách/năm để mình gợi ý trường phù hợp nhé?"
CHATBOT_ASK_SCHOOL = "Bạn muốn hỏi về trường nào? (VD: University of Melbourne, Toronto, NUS...)"
CHATBOT_ASK_ONE_SCHOOL = "Bạn đang nhắc đến nhiều trường. Bạn muốn mình trả lời về trường nào: {names}?"
CHATBOT_OVERVIEW_FOLLOWUP = "Bạn muốn biết thêm về học phí, hạn nộp hồ sơ hay điều kiện đầu vào của ngành nào?"
CHATBOT_NO_DATA = "Hệ thống chưa có thông tin {label} của {school}."
CHATBOT_NO_MAJOR = "{school} hiện chưa có ngành {major} trong hệ thống."

CHATBOT_INVALID_INTRO = "Mình thấy có thông tin chưa hợp lệ, bạn kiểm tra lại giúp mình nhé:"
CHATBOT_INVALID_GPA = "GPA {value} nằm ngoài khoảng 0–4.0 (thang 4.0)."
CHATBOT_INVALID_IELTS = "IELTS {value} nằm ngoài khoảng 0–9.0."
CHATBOT_INVALID_SAT = "SAT {value} nằm ngoài khoảng 400–1600."
CHATBOT_INVALID_BUDGET = "Ngân sách {value} USD không hợp lệ (cần là số dương)."

CHATBOT_RECOMMEND_INTRO = "Với {profile}, mình gợi ý {count} trường phù hợp:"
CHATBOT_RECOMMEND_MORE = "Ngoài ra còn {count} trường khác cũng đáp ứng; bạn nhập thêm ngành học hoặc ngân sách để mình thu hẹp nhé."
CHATBOT_RECOMMEND_NONE = "Với {profile}, hiện chưa có trường nào trong hệ thống đáp ứng đủ điều kiện."
CHATBOT_GAP_INTRO = "Những điểm đang chưa phù hợp:"
CHATBOT_GAP_GPA = "GPA {value} thấp hơn mức yêu cầu thấp nhất hiện có ({min} - {school})."
CHATBOT_GAP_IELTS = "IELTS {value} thấp hơn mức yêu cầu thấp nhất hiện có ({min} - {school})."
CHATBOT_GAP_SAT = "SAT {value} thấp hơn mức yêu cầu thấp nhất hiện có ({min} - {school})."
CHATBOT_GAP_BUDGET = "Ngân sách {value} USD/năm thấp hơn mức học phí thấp nhất hiện có ({min} USD/năm - {school})."
CHATBOT_GAP_COMBINED = "Từng điều kiện riêng lẻ đều có trường đáp ứng, nhưng chưa có trường nào đáp ứng đồng thời tất cả. Bạn thử nới bớt một điều kiện (ví dụ ngân sách hoặc ngành học) nhé."

CHATBOT_FIELD_GPA = "GPA phải nằm trong khoảng 0–4.0."
CHATBOT_FIELD_IELTS = "IELTS phải nằm trong khoảng 0–9.0."
CHATBOT_FIELD_BUDGET = "Ngân sách phải là số dương (USD/năm)."
CHATBOT_FIELD_NUMBER = "Vui lòng nhập một số hợp lệ."
CHATBOT_PROFILE_INVALID = "Vui lòng kiểm tra lại thông tin hồ sơ."
CHATBOT_PROFILE_EMPTY = "Vui lòng nhập ít nhất một thông tin: GPA, IELTS, ngành học hoặc ngân sách."

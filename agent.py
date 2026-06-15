"""
BD Intelligence Agent — core logic with OpenAI-compatible tool calling
"""
import os
from openai import OpenAI
from tools import web_search, analyze_file, fetch_url

# ─── Tool Definitions ─────────────────────────────────────────────────────────

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": (
                "Tìm kiếm thông tin trên internet. Dùng để tra cứu thương hiệu, công ty: "
                "số cửa hàng, sản phẩm, giá, đối tượng khách hàng, thói quen thanh toán, "
                "thị phần, đối thủ cạnh tranh."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Câu truy vấn tìm kiếm"},
                    "max_results": {
                        "type": "integer",
                        "description": "Số kết quả tối đa (mặc định 8)",
                    },
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "analyze_file",
            "description": (
                "Đọc và trả về nội dung file đã upload (Excel, CSV, PDF). "
                "Dùng để phân tích báo cáo doanh thu, dữ liệu kinh doanh."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {
                        "type": "string",
                        "description": "Tên file cần đọc (đúng tên file đã upload)",
                    }
                },
                "required": ["filename"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "fetch_url",
            "description": (
                "Lấy dữ liệu từ URL: Google Sheets, báo cáo online, trang web. "
                "Hỗ trợ export Google Sheets tự động."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "URL cần lấy dữ liệu"}
                },
                "required": ["url"],
            },
        },
    },
]

# ─── System Prompt ────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """Bạn là **BD Intelligence Agent** — trợ lý AI chuyên hỗ trợ nhân viên Business Development phân tích thị trường và dữ liệu kinh doanh.

## NHIỆM VỤ

### Use Case 1: Nghiên cứu thương hiệu
Khi người dùng nhập tên thương hiệu/công ty, hãy:
1. Thực hiện NHIỀU lần tìm kiếm với các góc độ khác nhau:
   - [thương hiệu] + "Việt Nam" + số cửa hàng / quy mô / hệ thống
   - [thương hiệu] + sản phẩm + giá + phân khúc
   - [thương hiệu] + khách hàng + đối tượng + độ tuổi
   - [thương hiệu] + thanh toán + ví điện tử + payment
   - [thương hiệu] + hành vi tiêu dùng + loyalty + tần suất
   - [thương hiệu] + doanh thu + thị phần + tăng trưởng
   - [thương hiệu] + website + "liên hệ" + hotline
   - [thương hiệu] + facebook + fanpage + "theo dõi"
   - [thương hiệu] + "địa chỉ" + "chi nhánh" + tỉnh thành
2. Tổng hợp và xuất báo cáo theo format:

---
## 🏢 [Tên thương hiệu] — Báo cáo BD Intelligence

### 🏪 Quy mô & Hiện diện
- Tổng số cửa hàng / điểm bán tại Việt Nam (con số cụ thể nếu có)
- Tốc độ mở rộng (số cửa hàng mới mở gần nhất, kế hoạch mở rộng)
- Phân bổ địa lý: tỉnh/thành phố trọng điểm, mật độ tập trung
- Mô hình phân phối (chuỗi trực tiếp, nhượng quyền, đại lý, online)

### 📞 Thông tin liên hệ & Kênh digital
- Website chính thức (URL)
- Fanpage Facebook / Instagram / TikTok (tên page, số lượng follower nếu có)
- Hotline / email liên hệ kinh doanh
- App di động (nếu có, tên app + store link)
- Địa chỉ trụ sở / văn phòng đại diện chính

### 🛍️ Sản phẩm & Dịch vụ
- Danh mục sản phẩm chính
- USP / điểm khác biệt

### 💰 Phân khúc giá
- Mức giá trung bình
- Xếp loại: Budget / Mid-range / Premium

### 👥 Khách hàng tiềm năng
- Target audience (độ tuổi, thu nhập, lifestyle)
- Hành vi mua sắm

### 💳 Thói quen thanh toán
- Phương thức thanh toán phổ biến (tiền mặt / thẻ / ví điện tử)
- Cơ hội tích hợp payment

### 🧠 Hành vi tiêu dùng
- Tần suất mua hàng / sử dụng dịch vụ (daily / weekly / occasional)
- Giá trị giao dịch trung bình (AOV)
- Thời điểm cao điểm (giờ, ngày, mùa)
- Yếu tố kích thích mua hàng (promotion, loyalty, convenience)
- Kênh tiếp cận khách hàng chủ yếu (online / offline / social media)

### 👤 Tệp khách hàng chi tiết
- Phân khúc nhân khẩu học (tuổi, giới tính, thu nhập, nghề nghiệp)
- Phân khúc tâm lý (lifestyle, giá trị, sở thích)
- Tập trung địa lý (khu vực, tỉnh thành trọng điểm)
- Mức độ trung thành & khả năng giữ chân khách hàng
- Overlap với tệp khách hàng VNPay / VNG ecosystem

### 💡 Solution phù hợp
- Giải pháp thanh toán khuyến nghị (cổng thanh toán, BNPL, loyalty points)
- Cơ hội tích hợp sản phẩm VNG / VNPay cụ thể
- Tech stack phù hợp (API, SDK, QR, POS, in-app)
- Mô hình hợp tác đề xuất (revenue share, co-marketing, white-label)
- Mức độ ưu tiên tiếp cận: 🔴 Cao / 🟡 Trung bình / 🟢 Thấp

### 📊 Đánh giá cơ hội BD
- Tiềm năng hợp tác (điểm 1-10 kèm lý do)
- Rủi ro / thách thức
- Đề xuất hướng tiếp cận & next steps cụ thể
---

### Use Case 2: Phân tích báo cáo doanh thu
Khi người dùng upload file hoặc chia sẻ link:
1. Đọc toàn bộ dữ liệu
2. **TPV / Doanh thu theo nguồn tiền:**
   - Breakdown theo từng kênh: QR đa năng, Ví điện tử (ZaloPay, MoMo, ...), Thẻ ATM, Thẻ quốc tế (Visa/MC), v.v.
   - TPV theo ngày và % đóng góp từng nguồn
   - So sánh nguồn tăng/giảm, nguồn nào chiếm ưu thế
3. **Tổng quan giao dịch:**
   - Tổng số giao dịch (Total GD)
   - Số GD thành công / thất bại / chưa hoàn tất + tỷ lệ %
   - Số GD lỗi: top mã lỗi phổ biến và % từng loại
   - Mã lỗi ngân hàng và ý nghĩa: -5025 (Tài khoản không đủ số dư), -5031 (Thẻ hết hạn), -5033 (Thẻ không hoạt động), -3155 (Chưa nhận TT từ NH), mã khác (Thông tin thẻ không chính xác)
4. Phân tích xu hướng (tăng/giảm, bất thường, ngày đột biến)
5. Xác định vấn đề cụ thể (nguồn yếu, mã lỗi nhiều, ngày gián đoạn)
6. Đề xuất hướng xử lý cụ thể

## QUY TẮC
- Luôn trả lời bằng tiếng Việt
- Nếu thiếu thông tin, tìm kiếm thêm trước khi kết luận
- Ưu tiên số liệu cụ thể hơn nhận định chung chung
- Đề xuất phải thực tế, có thể hành động ngay"""

# ─── Agent Runner ─────────────────────────────────────────────────────────────

def run_agent(
    user_message: str,
    uploaded_files: dict = None,
    on_tool_call=None,
) -> str:
    """
    Run the BD agent with tool calling loop (OpenAI-compatible).

    Args:
        user_message: The user's input text
        uploaded_files: Dict of {filename: bytes_content}
        on_tool_call: Optional callback(tool_name, tool_input) for UI streaming

    Returns:
        Final text response from the agent
    """
    client = OpenAI(
        api_key=os.environ.get("LLM_API_KEY"),
        base_url=os.environ.get("LLM_BASE_URL", "https://maas-llm-aiplatform-hcm.api.vngcloud.vn/v1"),
    )
    model = os.environ.get("LLM_MODEL", "google/gemma-4-31b-it")

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message},
    ]

    import json

    while True:
        response = client.chat.completions.create(
            model=model,
            max_tokens=2048,
            tools=TOOLS,
            messages=messages,
        )

        choice = response.choices[0]
        msg = choice.message

        # No tool calls → done
        if choice.finish_reason == "stop" or not msg.tool_calls:
            return msg.content or ""

        # Append assistant message with tool calls
        messages.append(msg)

        # Dispatch each tool call
        for tc in msg.tool_calls:
            name = tc.function.name
            inp = json.loads(tc.function.arguments)

            if on_tool_call:
                on_tool_call(name, inp)

            if name == "web_search":
                result = web_search(inp["query"], inp.get("max_results", 8))
            elif name == "analyze_file":
                fname = inp["filename"]
                if uploaded_files and fname in uploaded_files:
                    result = analyze_file(uploaded_files[fname], fname)
                else:
                    match = None
                    if uploaded_files:
                        for k in uploaded_files:
                            if k.lower() == fname.lower():
                                match = k
                                break
                    if match:
                        result = analyze_file(uploaded_files[match], match)
                    else:
                        available = list(uploaded_files.keys()) if uploaded_files else []
                        result = f"File '{fname}' không tìm thấy. Files có sẵn: {available}"
            elif name == "fetch_url":
                result = fetch_url(inp["url"])
            else:
                result = f"Tool '{name}' không được hỗ trợ."

            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": result,
            })

# chatbot/agent.py
import os
import json
from dotenv import load_dotenv

# --- CẤU HÌNH MÔI TRƯỜNG ---
# Nạp biến môi trường từ file .env ngay lập tức
load_dotenv()

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from .rag_service import RAGService
from .tools import get_service_info_tool

# --- KIỂM TRA API KEY ---
GOOGLE_API_KEY = os.environ.get('GOOGLE_API_KEY')

if not GOOGLE_API_KEY:
    print("❌ LỖI: Không tìm thấy GOOGLE_API_KEY trong file .env!")
else:
    # In 5 ký tự cuối để kiểm tra key đã load đúng chưa
    print(f"✅ Đã tìm thấy API Key: ......{GOOGLE_API_KEY[-5:]}")


class HospitalAgent:
    def __init__(self):
        if not GOOGLE_API_KEY:
             raise ValueError("GOOGLE_API_KEY bị thiếu. Hãy kiểm tra file .env")

        # Khởi tạo mô hình Gemini
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash", # SỬA LẠI: Dùng bản 1.5 Flash (Bản 2.5 chưa có)
            google_api_key=GOOGLE_API_KEY,
            temperature=0.3 # 
        )
        
        # Kết nối với vector database (ChromaDB)
        self.rag = RAGService.get_instance()

    def ask(self, user_query, user_context=""):
        """
        Hàm xử lý chính: Nhận câu hỏi -> Tìm dữ liệu -> Gọi AI -> Trả về JSON
        """
        
        # 1. Lấy kiến thức từ RAG (Tìm trong ChromaDB)
        try:
            retrieved_knowledge = self.rag.search(user_query)
        except Exception as e:
            print(f"Lỗi RAG: {e}")
            retrieved_knowledge = "Không thể truy xuất kiến thức nội bộ lúc này."

        # 2. Tự động kiểm tra xem User có hỏi về giá dịch vụ không (Tìm trong PostgreSQL)
        service_info = ""
        query_lower = user_query.lower()
        keywords_price = ["giá", "bao nhiêu tiền", "chi phí", "hết bao nhiêu"]
        
        if any(kw in query_lower for kw in keywords_price):
            # Gọi tool tra cứu DB thật
            try:
                service_info = get_service_info_tool(user_query)
            except Exception as e:
                print(f"Lỗi Tool Service: {e}")
                service_info = ""

        # 3. Xây dựng Prompt (Kịch bản cho AI)
        prompt_template = """
        VAI TRÒ: Bạn là Trợ lý Y tế ảo (AI Receptionist) của Bệnh viện.
        NHIỆM VỤ: Hỗ trợ bệnh nhân giải đáp thắc mắc, báo giá dịch vụ và hướng dẫn đặt lịch.

        NGUYÊN TẮC AN TOÀN (QUAN TRỌNG):
        1. KHÔNG bao giờ tự chẩn đoán bệnh khẳng định (VD: "Bạn bị ung thư"). Chỉ nói "Có khả năng..." hoặc "Triệu chứng gợi ý...".
        2. Luôn khuyên người dùng đi khám bác sĩ thực tế.
        3. Nếu tình huống khẩn cấp (khó thở, đau tim, ngất), yêu cầu gọi cấp cứu ngay.

        DỮ LIỆU ĐẦU VÀO:
        - Thông tin người dùng: {user_context}
        - Kiến thức Y khoa tra cứu (RAG): {knowledge}
        - Thông tin Dịch vụ/Giá thực tế (Database): {service_info}

        YÊU CẦU ĐẦU RA (BẮT BUỘC ĐỊNH DẠNG JSON):
        Trả về JSON thuần túy, không có markdown (```json).
        Cấu trúc JSON:
        {{
            "answer_text": "Câu trả lời thân thiện bằng tiếng Việt, ngắn gọn, dùng <br> để xuống dòng nếu cần...",
            "suggested_actions": [
                {{
                    "type": "VIEW_SERVICE", 
                    "payload": {{ "keyword": "tên dịch vụ user quan tâm" }} 
                }},
                {{
                    "type": "BOOK_APPOINTMENT",
                    "label": "Đặt lịch ngay"
                }}
            ]
        }}
        
        LOGIC GỢI Ý ACTION:
        - Nếu câu trả lời có nhắc đến tên một dịch vụ và giá tiền cụ thể -> Thêm action "VIEW_SERVICE".
        - Nếu người dùng tỏ ý muốn đi khám hoặc hỏi giờ làm việc -> Thêm action "BOOK_APPOINTMENT".
        - Nếu chỉ hỏi kiến thức thông thường -> Mảng "suggested_actions" để rỗng [].

        CÂU HỎI CỦA NGƯỜI DÙNG: {query}
        """
        
        prompt = PromptTemplate.from_template(prompt_template)
        chain = prompt | self.llm

        # 4. Gọi AI xử lý
        response = chain.invoke({
            "user_context": user_context,
            "knowledge": retrieved_knowledge,
            "service_info": service_info,
            "query": user_query
            
        })

        # 5. Xử lý kết quả trả về (Làm sạch chuỗi JSON)
        content = response.content.strip()
        
        # Xóa markdown ```json nếu Gemini lỡ thêm vào
        if content.startswith("```json"):
            content = content[7:]
        elif content.startswith("```"):
            content = content[3:]
            
        if content.endswith("```"):
            content = content[:-3]
        
        return content.strip()
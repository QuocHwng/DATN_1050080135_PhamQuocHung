# chatbot/tools.py
from django.utils import timezone
from api.models import Service, Appointment, UserAccount, Specialty
import datetime

def get_service_info_tool(keyword):
    """Tìm kiếm dịch vụ và giá tiền"""
    services = Service.objects.filter(name__icontains=keyword)[:5]
    if not services:
        return "Không tìm thấy dịch vụ nào khớp với yêu cầu."
    
    result = []
    for s in services:
        result.append(f"- {s.name}: {s.price:,.0f} VNĐ")
    return "\n".join(result)

def get_available_slots_tool(specialty_name=None, date_str=None):
    """
    Kiểm tra lịch trống. 
    Lưu ý: Logic này đơn giản hóa để AI tham khảo. 
    Thực tế AI sẽ trả về JSON để Frontend gọi API `available-slots` chuẩn xác hơn.
    """
    if not date_str:
        date_str = timezone.now().strftime('%Y-%m-%d')
    
    try:
        target_date = datetime.datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        return "Định dạng ngày không hợp lệ (cần YYYY-MM-DD)."

    # Tìm bác sĩ theo chuyên khoa
    doctors = UserAccount.objects.filter(role=UserAccount.Role.DOCTOR)
    if specialty_name:
        doctors = doctors.filter(doctor_profile__specialty__name__icontains=specialty_name)
    
    if not doctors.exists():
        return f"Không tìm thấy bác sĩ nào thuộc khoa {specialty_name}."

    # Giả lập trả về thông tin tổng quan
    return f"Hiện có {doctors.count()} bác sĩ trực vào ngày {date_str}. Vui lòng dùng tính năng Đặt lịch để xem giờ chi tiết."

# chatbot/tools.py

# from langchain.tools import tool
# from api.models import Service, UserAccount, Specialty
# from django.utils import timezone
# import datetime

# # --- CÔNG CỤ 1: TRA CỨU DỊCH VỤ VÀ GIÁ TIỀN ---

# @tool
# def get_service_info_tool(service_name: str) -> str:
#     """
#     Sử dụng công cụ này khi người dùng hỏi về thông tin, giá cả, chi phí, hoặc hỏi xem phòng khám có cung cấp một dịch vụ y tế cụ thể nào không.
#     Ví dụ: "Giá chụp X-quang bao nhiêu?", "Phòng khám có xét nghiệm máu không?".
#     Đầu vào của công cụ này phải là một chuỗi ký tự (string) chứa tên của dịch vụ mà người dùng quan tâm.
#     """
#     try:
#         services = Service.objects.filter(name__icontains=service_name)[:5] # Giới hạn 5 kết quả
#         if not services.exists():
#             return f"Không tìm thấy dịch vụ nào có tên chứa '{service_name}' trong danh mục của phòng khám."
        
#         results = ["Dưới đây là thông tin các dịch vụ liên quan tôi tìm thấy:"]
#         for s in services:
#             # Dùng f-string để định dạng số có dấu phẩy
#             price_formatted = f"{int(s.price):,}".replace(',', '.')
#             results.append(f"- Dịch vụ '{s.name}' có giá: {price_formatted} VNĐ.")
        
#         return "\n".join(results)
#     except Exception as e:
#         # Ghi lại lỗi để bạn có thể debug
#         print(f"Lỗi trong get_service_info tool: {e}")
#         return "Xin lỗi, đã có lỗi xảy ra khi tôi cố gắng tra cứu thông tin dịch vụ."


# # --- CÔNG CỤ 2: TRA CỨU CHUYÊN KHOA VÀ BÁC SĨ ---

# @tool
# def get_specialty_and_doctor_info(specialty_name: str) -> str:
#     """
#     Sử dụng công cụ này khi người dùng hỏi về các chuyên khoa của phòng khám, hoặc hỏi về các bác sĩ thuộc một chuyên khoa cụ thể.
#     Ví dụ: "Phòng khám có khoa da liễu không?", "Bác sĩ khoa tim mạch là ai?".
#     Đầu vào của công cụ này phải là một chuỗi ký tự (string) chứa tên của chuyên khoa.
#     """
#     try:
#         specialties = Specialty.objects.filter(name__icontains=specialty_name)
#         if not specialties.exists():
#             # Nếu không tìm thấy chuyên khoa, thử tìm bác sĩ theo tên chuyên khoa
#             doctors_by_specialty = UserAccount.objects.filter(
#                 role=UserAccount.Role.DOCTOR,
#                 doctor_profile__specialty__name__icontains=specialty_name
#             )
#             if not doctors_by_specialty.exists():
#                 return f"Không tìm thấy chuyên khoa hay bác sĩ nào liên quan đến '{specialty_name}'."
            
#             doctor_names = ", ".join([doc.get_full_name() for doc in doctors_by_specialty])
#             return f"Tìm thấy các bác sĩ thuộc chuyên khoa liên quan đến '{specialty_name}': {doctor_names}."

#         results = []
#         for specialty in specialties:
#             doctors = UserAccount.objects.filter(doctor_profile__specialty=specialty)
#             doctor_names = ", ".join([doc.get_full_name() for doc in doctors]) if doctors.exists() else "Hiện chưa có thông tin bác sĩ"
#             results.append(f"- Chuyên khoa: {specialty.name}. Các bác sĩ trong khoa: {doctor_names}.")

#         return "\n".join(results)
#     except Exception as e:
#         print(f"Lỗi trong get_specialty_and_doctor_info tool: {e}")
#         return "Xin lỗi, đã có lỗi xảy ra khi tôi cố gắng tra cứu thông tin chuyên khoa."

# --- BỎ CÔNG CỤ get_available_slots_tool ---
# Lý do: Việc kiểm tra lịch trống rất phức tạp và đã có API riêng cho nó.
# Việc để AI tự làm có thể gây ra thông tin sai lệch.
# Thay vào đó, chúng ta sẽ để AI hướng dẫn người dùng sử dụng tính năng Đặt lịch.
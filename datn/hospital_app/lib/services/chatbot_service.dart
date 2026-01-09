// // lib/services/chatbot_service.dart

// import 'package:hospital_app/services/dio_client.dart';

// class ChatbotService {
//   // 1. Lấy instance Dio đã được cấu hình (có token, có base_url)
//   final _dio = DioClient().dio;

//   // 2. Thay thế hoàn toàn hàm ask cũ bằng hàm mới này
//   Future<String> ask(String message) async {
//     try {
//       // Gửi một request POST đến endpoint /chatbot/ask/
//       // mà chúng ta đã tạo ở Django
//       final response = await _dio.post(
//         '/chatbot/ask/', 
//         data: {'message': message}, // Gửi tin nhắn của người dùng trong body
//       );
      
//       // 3. Phân tích JSON trả về và lấy ra câu trả lời của bot
//       // Dựa trên `return Response({'reply': bot_reply})` ở backend
//       return response.data['reply'] as String;
      
//     } catch (e) {
//       // 4. Nếu có bất kỳ lỗi nào (mất mạng, lỗi server 500, v.v.)
//       // thì trả về một thông báo lỗi thân thiện cho người dùng.
//       print('Lỗi khi gọi API Chatbot: $e');
//       return 'Xin lỗi, tôi đang gặp sự cố kết nối. Vui lòng thử lại sau.';
//     }
//   }
// }

// lib/services/chatbot_service.dart
// import 'package:hospital_app/models/chat_message.dart';
// import 'package:hospital_app/services/dio_client.dart';

// class ChatbotService {
//   final _dio = DioClient().dio;

//   Future<ChatMessage> ask(String message) async {
//     try {
//       // <<< SỬA LẠI ĐÚNG ĐƯỜNG DẪN Ở ĐÂY >>>
//       final response = await _dio.post(
//         '/api/chatbot/ask/', 
//         data: {'message': message},
//       );
      
//       final data = response.data as Map<String, dynamic>;

//       return ChatMessage(
//         text: data['answer_text'] as String? ?? 'Lỗi không có nội dung trả lời.',
//         author: ChatAuthor.bot,
//         timestamp: DateTime.now(),
//         suggestedActions: List<String>.from(data['suggested_actions'] ?? []),
//       );
//     } catch (e) {
//       print('Lỗi khi gọi API Chatbot: $e');
//       return ChatMessage(
//         text: 'Xin lỗi, tôi đang gặp sự cố kết nối. Vui lòng thử lại sau.',
//         author: ChatAuthor.bot,
//         timestamp: DateTime.now(),
//       );
//     }
//   }
// }

// lib/services/chatbot_service.dart

import 'package:hospital_app/models/chat_message.dart';
import 'package:hospital_app/services/dio_client.dart';

class ChatbotService {
  final _dio = DioClient().dio;

  // Hàm ask bây giờ trả về một ChatMessage hoàn chỉnh
  Future<ChatMessage> ask(String message) async {
    try {
      final response = await _dio.post(
        '/api/chatbot/ask/', // Đảm bảo URL này là đúng
        data: {'message': message},
      );
      
      // `response.data` bây giờ là một Map<String, dynamic>
      final data = response.data as Map<String, dynamic>;

      // Lấy danh sách actions từ JSON, đảm bảo an toàn
      final actionsData = data['suggested_actions'] as List? ?? [];
      final suggestedActions = actionsData.map((action) {
        // Chỉ lấy 'label' để hiển thị, hoặc bạn có thể tạo một model Action riêng
        return (action as Map<String, dynamic>)['label'] as String? ?? '';
      }).toList();

      // Tạo đối tượng ChatMessage từ dữ liệu đã parse
      return ChatMessage(
        text: data['answer_text'] as String? ?? 'Không có nội dung trả lời.',
        author: ChatAuthor.bot,
        timestamp: DateTime.now(),
        suggestedActions: suggestedActions,
      );
      
    } catch (e) {
      print('Lỗi khi gọi hoặc parse API Chatbot: $e');
      // Trả về một tin nhắn lỗi
      return ChatMessage(
        text: 'Xin lỗi, tôi đang gặp sự cố kết nối. Vui lòng thử lại sau.',
        author: ChatAuthor.bot,
        timestamp: DateTime.now(),
      );
    }
  }
}
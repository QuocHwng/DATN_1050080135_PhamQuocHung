// // lib/providers/chatbot_provider.dart

// import 'dart:async';
// import 'package:flutter_riverpod/flutter_riverpod.dart';
// import 'package:hospital_app/models/chat_message.dart';
// import 'package:hospital_app/services/chatbot_service.dart';

// // Provider cho Service
// final chatbotServiceProvider = Provider((ref) => ChatbotService());

// // Provider chính quản lý danh sách tin nhắn
// final chatbotProvider =
//     NotifierProvider.autoDispose<ChatbotNotifier, List<ChatMessage>>(
//         ChatbotNotifier.new); // SỬA Ở ĐÂY

// class ChatbotNotifier extends Notifier<List<ChatMessage>> {
//   // KHÔNG CẦN constructor và `_ref` nữa

//   @override
//   List<ChatMessage> build() {
//     // 1. Thêm phương thức build() để trả về state ban đầu
//     return [];
//   }

//   // Hàm để gửi tin nhắn
//   Future<void> sendMessage(String text) async {
//     if (text.trim().isEmpty) return;

//     // 1. Thêm tin nhắn của người dùng vào danh sách
//     final userMessage = ChatMessage(
//       text: text,
//       author: ChatAuthor.user,
//       timestamp: DateTime.now(),
//     );
//     state = [...state, userMessage];

//     // 2. Gọi service để lấy câu trả lời của bot
//     try {
//       // 2. Dùng `ref.read` (biến `ref` có sẵn trong Notifier)
//       // final botReplyText = await ref.read(chatbotServiceProvider).ask(text);
//       final botMessage = await ref.read(chatbotServiceProvider).ask(text);
//       // 3. Thêm tin nhắn của bot vào danh sách
//       state = [...state, botMessage];
//     } catch (e) {
//       // Xử lý nếu có lỗi
//       final errorMessage = ChatMessage(
//         text: 'Xin lỗi, đã có lỗi xảy ra. Vui lòng thử lại sau.',
//         author: ChatAuthor.bot,
//         timestamp: DateTime.now(),
//       );
//       state = [...state, errorMessage];
//     }
//   }
// }

// lib/providers/chatbot_provider.dart

// import 'dart:async';
// import 'package:flutter_riverpod/flutter_riverpod.dart';
// import 'package:hospital_app/models/chat_message.dart';
// import 'package:hospital_app/services/chatbot_service.dart';

// // Provider cho Service (không thay đổi)
// final chatbotServiceProvider = Provider.autoDispose((ref) => ChatbotService());

// // Provider chính quản lý danh sách tin nhắn (dùng NotifierProvider)
// final chatbotProvider = 
//     NotifierProvider<ChatbotNotifier, List<ChatMessage>>(
//         ChatbotNotifier.new);

// class ChatbotNotifier extends Notifier<List<ChatMessage>> {
  
//   @override
//   List<ChatMessage> build() {
//     // Trả về state ban đầu là một danh sách rỗng
//     return [];
//   }

//   // Hàm để gửi tin nhắn (đã sửa lỗi và tối ưu)
  
//   Future<void> sendMessage(String text) async {
//     if (text.trim().isEmpty) return;

//     // 1. Thêm tin nhắn của người dùng (không đổi)
//     final userMessage = ChatMessage(
//       text: text,
//       author: ChatAuthor.user,
//       timestamp: DateTime.now(),
//     );
//     state = [...state, userMessage];
    
//     // 2. Thêm tin nhắn "đang gõ..." (không đổi)
//     final typingMessage = ChatMessage(text: '...', author: ChatAuthor.bot, timestamp: DateTime.now());
//     state = [...state, typingMessage];

//     // 3. Gọi service và nhận về một đối tượng ChatMessage hoàn chỉnh
//     try {
//       // `botMessage` bây giờ đã là một object ChatMessage
//       final botMessage = await ref.read(chatbotServiceProvider).ask(text);
      
//       // 4. Cập nhật state bằng cách thay thế "..." bằng tin nhắn thật
//       state = [
//         for (final message in state)
//           if (message == typingMessage) botMessage else message,
//       ];

//     } catch (e) {
//       final errorMessage = ChatMessage(
//         text: 'Xin lỗi, đã có lỗi xảy ra. Vui lòng thử lại sau.',
//         author: ChatAuthor.bot,
//         timestamp: DateTime.now(),
//       );
//       // Thay thế "..." bằng tin nhắn lỗi
//       state = [
//         for (final message in state)
//           if (message == typingMessage) errorMessage else message,
//       ];
//     }
//   }
// }

// lib/providers/chatbot_provider.dart

import 'dart:async';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:hospital_app/models/chat_message.dart';
import 'package:hospital_app/services/chatbot_service.dart';

// Provider cho Service (không thay đổi)
final chatbotServiceProvider = Provider.autoDispose((ref) => ChatbotService());

// Provider chính quản lý danh sách tin nhắn
final chatbotProvider = 
    NotifierProvider<ChatbotNotifier, List<ChatMessage>>(
        ChatbotNotifier.new);

class ChatbotNotifier extends Notifier<List<ChatMessage>> {
  
  @override
  List<ChatMessage> build() {
    // Trạng thái ban đầu của cuộc trò chuyện là một danh sách rỗng
    return [];
  }

  /// Gửi một tin nhắn mới và nhận phản hồi từ bot
  Future<void> sendMessage(String text) async {
    if (text.trim().isEmpty) return;

    // 1. Thêm ngay lập tức tin nhắn của người dùng vào danh sách để hiển thị
    final userMessage = ChatMessage(
      text: text,
      author: ChatAuthor.user,
      timestamp: DateTime.now(),
    );
    state = [...state, userMessage];
    
    // 2. Thêm một tin nhắn "đang gõ..." giả để cải thiện trải nghiệm người dùng
    final typingMessage = ChatMessage(text: '...', author: ChatAuthor.bot, timestamp: DateTime.now());
    state = [...state, typingMessage];

    try {
      // 3. Gọi đến service để lấy câu trả lời thật từ API
      // Hàm `ask` bây giờ trả về một đối tượng `ChatMessage` hoàn chỉnh
      final botMessage = await ref.read(chatbotServiceProvider).ask(text);
      
      // 4. Cập nhật lại state: thay thế tin nhắn "..." bằng tin nhắn thật của bot
      state = [
        for (final message in state)
          if (message == typingMessage) botMessage else message,
      ];

    } catch (e) {
      // Xử lý nếu có lỗi xảy ra trong quá trình gọi API
      final errorMessage = ChatMessage(
        text: 'Xin lỗi, đã có lỗi xảy ra. Vui lòng thử lại sau.',
        author: ChatAuthor.bot,
        timestamp: DateTime.now(),
      );
      
      // Thay thế tin nhắn "..." bằng tin nhắn lỗi
      state = [
        for (final message in state)
          if (message == typingMessage) errorMessage else message,
      ];
    }
  }
}

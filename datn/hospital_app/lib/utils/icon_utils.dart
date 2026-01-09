// lib/utils/icon_utils.dart

import 'package:flutter/material.dart';

// Hàm này sẽ trả về một IconData dựa trên tên chuyên khoa
// Đây là một cách đơn giản, bạn có thể mở rộng bằng cách lưu icon name trong database
IconData getIconForSpecialty(String specialtyName) {
  final name = specialtyName.toLowerCase();
  if (name.contains('tim mạch')) return Icons.favorite_border;
  if (name.contains('xương khớp')) return Icons.personal_injury_outlined;
  if (name.contains('da liễu')) return Icons.face_retouching_natural;
  
  if (name.contains('hô hấp')) return Icons.air_outlined;
  if (name.contains('thần kinh')) return Icons.psychology_outlined;
  if (name.contains('sản')) return Icons.pregnant_woman_outlined;
  if (name.contains('nhi')) return Icons.child_care_outlined;
  
  // Icon mặc định
  return Icons.medical_services_outlined;
}
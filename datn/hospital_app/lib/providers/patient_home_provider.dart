// lib/providers/patient_home_provider.dart

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:hospital_app/models/appointment.dart';
import 'package:hospital_app/providers/appointments_provider.dart';

/// Provider này sẽ theo dõi `patientAppointmentsProvider`,
/// lọc ra các lịch hẹn đã hoàn thành và trả về lịch hẹn gần nhất.
final lastCompletedAppointmentProvider = Provider.autoDispose<Appointment?>((ref) {
  // Lắng nghe provider chứa tất cả lịch hẹn của bệnh nhân
  final appointmentsAsync = ref.watch(patientAppointmentsProvider);

  return appointmentsAsync.when(
    data: (appointments) {
      if (appointments.isEmpty) return null;

      final completedAppointments = appointments
          .where((app) => app.status == 'COMPLETED')
          .toList();

      if (completedAppointments.isEmpty) return null;

      completedAppointments.sort((a, b) => b.appointmentTime.compareTo(a.appointmentTime));
      
      return completedAppointments.first;
    },
    loading: () => null,
    error: (err, stack) => null,
  );
});
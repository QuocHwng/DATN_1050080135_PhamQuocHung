
// lib/services/admin_report_service.dart
import 'package:hospital_app/models/report_data_point.dart'; // <<< IMPORT MODEL TỪ FILE RIÊNG
import 'package:hospital_app/services/dio_client.dart';
import 'package:intl/intl.dart';
import 'package:hospital_app/providers/admin_reports_provider.dart';


class AdminReportService {
  final _dio = DioClient().dio;

  Future<List<ReportDataPoint>> getAppointmentsOverTime(DateTime startDate, DateTime endDate) async {
    final dateFormat = DateFormat('yyyy-MM-dd');
    try {
      final response = await _dio.get(
        '/api/admin/reports/appointments-over-time/',
        queryParameters: {
          'start_date': dateFormat.format(startDate),
          'end_date': dateFormat.format(endDate),
        },
      );
      final data = response.data as List;
      return data.map((json) {
        return ReportDataPoint(
          date: DateTime.parse(json['date']),
          count: json['count'],
        );
      }).toList();
    } catch (e) {
      rethrow;
    }
  }

  Future<List<StockReportPoint>> getStockOverTimeReport(ReportTimeRange range) async {
    final response = await _dio.get(
      '/api/admin/reports/stock-over-time/',
      queryParameters: {'range': range == ReportTimeRange.week ? 'week' : 'month'},
    );
    final data = response.data as List;
    return data.map((json) => StockReportPoint(
      date: DateTime.parse(json['date']),
      stockIn: json['stock_in'],
      stockOutManual: json['stock_out_manual'],
      stockOutPrescription: json['stock_out_prescription'],
    )).toList();
  }

  Future<List<AppointmentStatusReport>> getAppointmentStatusReport() async {
    try {
      final response = await _dio.get('/api/admin/reports/appointment-status/');
      final data = response.data as List;
      return data.map((json) => AppointmentStatusReport(
        statusDisplay: json['status_display'],
        count: json['count'],
      )).toList();
    } catch (e) {
      rethrow;
    }
  }

  Future<StockSummaryReport> getStockSummaryReport() async {
    try {
      final response = await _dio.get('/api/admin/reports/stock-summary/');
      final data = response.data as Map<String, dynamic>;
      return StockSummaryReport(
        stockIn: data['stock_in'] ?? 0,
        stockOutManual: data['stock_out_manual'] ?? 0,
        stockOutPrescription: data['stock_out_prescription'] ?? 0,
      );
    } catch (e) {
      rethrow;
    }
  }
  
  Future<List<StockReportPoint>> getStockReportOverTime(DateTime start, DateTime end) async {
   
  final dateFormat = DateFormat('yyyy-MM-dd');
    
  try {
    final response = await _dio.get(
      '/api/admin/reports/stock-over-time/',
      queryParameters: {
        'start_date': dateFormat.format(start),
          'end_date': dateFormat.format(end),
      },
    );

    return (response.data as List)
        .map((e) => StockReportPoint.fromJson(e))
        .toList();
  } catch (e) {
    rethrow;
  }
  }

  Future<List<TopDoctorReport>> getTopDoctorsReport() async {
    final response = await _dio.get('/api/admin/reports/top-doctors/');
    final data = response.data as List;
    return data.map((json) => TopDoctorReport(
      doctorName: json['doctor_name'],
      completedCount: json['completed_count'],
    )).toList();
  }
}
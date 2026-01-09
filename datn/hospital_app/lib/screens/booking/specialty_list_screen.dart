// // lib/screens/booking/specialty_list_screen.dart
// import 'package:flutter/material.dart';
// import 'package:flutter_riverpod/flutter_riverpod.dart';
// import 'package:go_router/go_router.dart';
// import 'package:hospital_app/providers/specialty_provider.dart';

// class SpecialtyListScreen extends ConsumerWidget {
//   const SpecialtyListScreen({Key? key}) : super(key: key);
//   // final int? patientId; // Thêm tham số
//   // const SpecialtyListScreen({this.patientId, Key? key}) : super(key: key);

//   @override
//   Widget build(BuildContext context, WidgetRef ref) {
//     final specialtiesState = ref.watch(specialtyListProvider);

//     return Scaffold(
//       appBar: AppBar(title: const Text('Chọn Chuyên khoa')),
//       body: specialtiesState.when(
//         loading: () => const Center(child: CircularProgressIndicator()),
//         error: (e, s) => Center(child: Text('Lỗi tải chuyên khoa: $e')),
//         data: (specialties) {
//           return ListView.separated(
//             itemCount: specialties.length,
//             separatorBuilder: (context, index) => const Divider(height: 1),
//             itemBuilder: (context, index) {
//               final specialty = specialties[index];
//               return ListTile(
//                 title: Text(specialty.name, style: const TextStyle(fontSize: 16)),
//                 trailing: const Icon(Icons.arrow_forward_ios, size: 16),
//                 onTap: () {
//                   // Điều hướng đến màn hình chọn bác sĩ, truyền specialty.id
//                   // context.push('/patient/home/search-doctors-by-specialty/${specialty.id}');
//                   context.push('/patient/home/doctors-by-specialty/${specialty.id}');
//                   // context.push('/patient/home/select-service/${specialty.id}');
//                 },
//               );
//             },
//           );
//         },
//       ),
//     );
//   }
// }
// lib/screens/booking/specialty_list_screen.dart

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:hospital_app/models/specialty.dart';
import 'package:hospital_app/providers/specialty_provider.dart';
import 'package:hospital_app/utils/icon_utils.dart'; // <<< THÊM IMPORT

class SpecialtyListScreen extends ConsumerStatefulWidget {
  const SpecialtyListScreen({super.key});

  @override
  ConsumerState<SpecialtyListScreen> createState() => _SpecialtyListScreenState();
}

class _SpecialtyListScreenState extends ConsumerState<SpecialtyListScreen> {
  String _searchQuery = '';

  @override
  Widget build(BuildContext context) {
    final specialtiesAsync = ref.watch(specialtyListProvider);

    return Scaffold(
      appBar: AppBar(
        title: const Text('Chọn Chuyên khoa'),
      ),
      body: Column(
        children: [
          // --- Thanh tìm kiếm ---
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
            child: TextField(
              onChanged: (value) => setState(() => _searchQuery = value.toLowerCase()),
              decoration: InputDecoration(
                hintText: 'Tìm kiếm chuyên khoa...',
                prefixIcon: const Icon(Icons.search),
                border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
              ),
            ),
          ),

          // --- Lưới các chuyên khoa ---
          Expanded(
            child: specialtiesAsync.when(
              loading: () => const Center(child: CircularProgressIndicator()),
              error: (err, stack) => Center(child: Text('Lỗi tải dữ liệu: $err')),
              data: (specialties) {
                final filteredSpecialties = specialties.where((s) {
                  return s.name.toLowerCase().contains(_searchQuery);
                }).toList();

                if (filteredSpecialties.isEmpty) {
                  return const Center(child: Text('Không tìm thấy chuyên khoa nào.'));
                }
                
                return GridView.builder(
                  padding: const EdgeInsets.all(16.0),
                  gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
                    crossAxisCount: 2,       // 2 cột
                    crossAxisSpacing: 16.0,  // Khoảng cách ngang
                    mainAxisSpacing: 16.0,   // Khoảng cách dọc
                    childAspectRatio: 1.2,     // Tỉ lệ chiều rộng/cao của mỗi ô
                  ),
                  itemCount: filteredSpecialties.length,
                  itemBuilder: (context, index) {
                    final specialty = filteredSpecialties[index];
                    return _SpecialtyCard(specialty: specialty);
                  },
                );
              },
            ),
          ),
        ],
      ),
    );
  }
}

// ============== WIDGET CARD CHO MỖI CHUYÊN KHOA ==============
class _SpecialtyCard extends StatelessWidget {
  final Specialty specialty;
  const _SpecialtyCard({required this.specialty});

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    
    return Card(
      elevation: 3.0,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
      child: InkWell(
        borderRadius: BorderRadius.circular(16),
        onTap: () {
          // Điều hướng đến màn hình danh sách bác sĩ đã được lọc theo chuyên khoa
          context.push('/patient/home/doctors-by-specialty/${specialty.id}');
        },
        child: Padding(
          padding: const EdgeInsets.all(16.0),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              CircleAvatar(
                radius: 24,
                backgroundColor: theme.colorScheme.primary.withOpacity(0.1),
                child: Icon(
                  getIconForSpecialty(specialty.name), // Lấy icon động
                  size: 28,
                  color: theme.colorScheme.primary,
                ),
              ),
              const Spacer(),
              Text(
                specialty.name,
                style: theme.textTheme.titleMedium?.copyWith(fontWeight: FontWeight.bold),
                maxLines: 2,
                overflow: TextOverflow.ellipsis,
              ),
            ],
          ),
        ),
      ),
    );
  }
}
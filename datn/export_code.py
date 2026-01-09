import os
import sys
import platform

# Cố gắng import thư viện docx và xử lý nếu chưa cài đặt
try:
    import docx
    from docx.shared import Pt, RGBColor
    from docx.enum.style import WD_STYLE_TYPE
except ImportError:
    print("Lỗi: Thư viện 'python-docx' chưa được cài đặt.")
    print("Vui lòng chạy lệnh: pip install python-docx")
    sys.exit(1)

# Lớp LogColors chỉ kích hoạt màu sắc trên các hệ thống hỗ trợ
class LogColors:
    # Kiểm tra xem có phải đang chạy trên Windows không
    is_windows = platform.system() == "Windows"
    
    # Kích hoạt xử lý mã màu trên Windows Terminal/PowerShell mới
    if is_windows:
        os.system('') # Lệnh này kích hoạt bộ xử lý VT100
        
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

    @classmethod
    def disable(cls):
        """Vô hiệu hóa tất cả các mã màu."""
        cls.HEADER = ''
        cls.OKBLUE = ''
        cls.OKGREEN = ''
        cls.WARNING = ''
        cls.FAIL = ''
        cls.ENDC = ''
        cls.BOLD = ''

# Vô hiệu hóa màu nếu terminal không phải là TTY (ví dụ khi chuyển hướng output ra file)
if not sys.stdout.isatty():
    LogColors.disable()

def setup_code_style(document):
    """Tạo một style tùy chỉnh cho các khối code trong Word."""
    style_name = 'CodeBlock'
    try:
        styles = document.styles
        if style_name not in styles:
            code_style = styles.add_style(style_name, WD_STYLE_TYPE.PARAGRAPH)
            font = code_style.font
            font.name = 'Courier New'
            font.size = Pt(10)
            
            # Sử dụng try-except cho thuộc tính .shading để tương thích ngược
            try:
                shading = code_style.paragraph_format.shading
                shading.background_color = RGBColor(240, 240, 240)
            except AttributeError:
                print(f"{LogColors.WARNING}Cảnh báo: Phiên bản python-docx của bạn không hỗ trợ tô nền. Vui lòng nâng cấp với 'pip install --upgrade python-docx' để có định dạng tốt hơn.{LogColors.ENDC}")

            paragraph_format = code_style.paragraph_format
            paragraph_format.space_before = Pt(6)
            paragraph_format.space_after = Pt(6)
        return styles[style_name]
    except Exception as e:
        print(f"{LogColors.WARNING}Cảnh báo: Không thể tạo style 'CodeBlock'. Sẽ sử dụng định dạng cơ bản. Lỗi: {e}{LogColors.ENDC}")
        return None

def generate_project_to_word(start_path, output_file):
    """
    Duyệt qua cấu trúc thư mục của dự án và ghi vào file Word (.docx).
    """
    excluded_dirs = {'.git', 'node_modules', '__pycache__', 'venv', '.vscode', 'dist', 'build', 'env', 'migrations'}
    excluded_extensions = {'.pyc', '.log', '.tmp', '.DS_Store', '.swp', '.exe', '.dll', '.obj', '.docx'}
    excluded_files = {os.path.basename(output_file), os.path.basename(sys.argv[0])}

    print(f"\n{LogColors.HEADER}Bắt đầu quá trình xuất dự án ra file Word...{LogColors.ENDC}")
    print(f"Dự án tại: {LogColors.BOLD}{os.path.abspath(start_path)}{LogColors.ENDC}")
    print(f"File output: {LogColors.BOLD}{output_file}{LogColors.ENDC}\n")

    document = docx.Document()
    code_style = setup_code_style(document)
    document.add_heading(f'Cấu trúc và nội dung dự án', level=0)
    document.add_paragraph(f"Đường dẫn: {os.path.abspath(start_path)}")

    try:
        for root, dirs, files in os.walk(start_path, topdown=True):
            relative_root = os.path.relpath(root, start_path)
            if relative_root == ".": relative_root = os.path.basename(start_path)
            print(f"{LogColors.OKBLUE}📂 Đang quét thư mục: {relative_root}/{LogColors.ENDC}")

            original_dirs = set(dirs)
            dirs[:] = [d for d in dirs if d not in excluded_dirs]
            skipped_dirs = original_dirs - set(dirs)
            for skipped in skipped_dirs:
                print(f"{LogColors.WARNING}   -> Bỏ qua thư mục: {skipped}/{LogColors.ENDC}")

            level = relative_root.count(os.sep)
            heading_level = min(level + 1, 6)
            document.add_heading(f"📂 {os.path.basename(root)}/", level=heading_level)

            for filename in sorted(files):
                if filename in excluded_files or any(filename.endswith(ext) for ext in excluded_extensions):
                    continue
                
                print(f"{LogColors.OKGREEN}   [+] Đang đọc và ghi file: {filename}{LogColors.ENDC}")
                p = document.add_paragraph()
                p.add_run(f"📄 {filename}").bold = True

                try:
                    file_path = os.path.join(root, filename)
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as content_file:
                        content = content_file.read()
                        if content:
                            if code_style:
                                document.add_paragraph(content, style=code_style)
                            else:
                                p_code = document.add_paragraph()
                                run = p_code.add_run(content)
                                font = run.font
                                font.name = 'Courier New'
                                font.size = Pt(10)
                except Exception as e:
                    log_msg = f"   [!] Lỗi khi đọc file {filename}: {e}"
                    print(f"{LogColors.FAIL}{log_msg}{LogColors.ENDC}")
                    p_error = document.add_paragraph()
                    run = p_error.add_run(f"--> Không thể đọc file này: {e}")
                    run.italic = True
                    run.font.color.rgb = RGBColor(255, 0, 0)
        
        document.save(output_file)
        print(f"\n{LogColors.OKGREEN}{LogColors.BOLD}✅ Đã xuất thành công cấu trúc dự án vào file Word: {os.path.abspath(output_file)}{LogColors.ENDC}")

    except Exception as e:
        print(f"\n{LogColors.FAIL}{LogColors.BOLD}❌ Đã xảy ra lỗi nghiêm trọng khi ghi file Word: {e}{LogColors.ENDC}")

if __name__ == "__main__":
    while True:
        project_path_input = input(f"{LogColors.BOLD}Vui lòng nhập đường dẫn đến thư mục dự án của bạn: {LogColors.ENDC}").strip()
        project_path = os.path.normpath(project_path_input.strip('"\''))
        if os.path.isdir(project_path):
            break
        else:
            print(f"{LogColors.FAIL}Đường dẫn không hợp lệ. Vui lòng thử lại.{LogColors.ENDC}")
    
    project_name = os.path.basename(project_path)
    output_filename_str = f"Bản Thiết Kế {project_name} v4.docx"
    output_filepath = os.path.join(project_path, output_filename_str)
    
    generate_project_to_word(project_path, output_filepath)
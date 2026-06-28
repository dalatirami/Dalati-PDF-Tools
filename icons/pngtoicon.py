from PIL import Image
import os

def create_windows_icon(png_file_path, output_ico_path):
    try:
        # فتح صورة الشعار (PNG)
        img = Image.open(png_file_path)
        
        # قائمة بالمقاسات القياسية التي يحتاجها الويندوز لشريط المهام وسطح المكتب
        icon_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
        
        # حفظ الصورة بصيغة ICO مع دمج كل المقاسات بداخلها
        img.save(output_ico_path, format='ICO', sizes=icon_sizes)
        print(f"✅ Success! Icon saved at: {output_ico_path}")
        
    except FileNotFoundError:
        print(f"❌ Error: Could not find the file '{png_file_path}'")
    except Exception as e:
        print(f"❌ An error occurred: {e}")

# مسار الشعار
input_image = "icons/logo.png"

# اسم ملف الأيقونة الذي سيتم توليده
output_icon = "icons/app_icon.ico"

# تشغيل دالة التحويل
create_windows_icon(input_image, output_icon)
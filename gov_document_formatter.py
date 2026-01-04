import re
import os
import json
import tkinter as tk
from tkinter import filedialog, messagebox
from docx import Document
from docx.shared import Pt, Inches, RGBColor, Mm
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.enum.dml import MSO_THEME_COLOR_INDEX
from docx.shared import Cm
import sys
import argparse

# 配置文件路径
CONFIG_FILE = "doc_formatter_config.json"

def load_config():
    """加载配置，获取用户常用目录"""
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            try:
                return json.load(f)
            except:
                return {"recent_dirs": []}
    return {"recent_dirs": []}

def save_config(config):
    """保存配置，记录用户常用目录"""
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

def update_recent_dirs(file_path):
    """更新最近使用的目录列表"""
    config = load_config()
    dir_path = os.path.dirname(file_path)
    
    # 如果目录已存在，先移除
    if dir_path in config["recent_dirs"]:
        config["recent_dirs"].remove(dir_path)
    
    # 添加到列表开头
    config["recent_dirs"].insert(0, dir_path)
    
    # 只保留最近的5个目录
    if len(config["recent_dirs"]) > 5:
        config["recent_dirs"] = config["recent_dirs"][:5]
    
    save_config(config)
    return dir_path

def get_most_frequent_dir():
    """获取最常使用的目录"""
    config = load_config()
    if config["recent_dirs"]:
        return config["recent_dirs"][0]
    return os.path.expanduser("~")  # 默认用户主目录

def set_page_formatting(doc):
    """设置页面格式，符合政府公文规范"""
    section = doc.sections[0]  # 获取第一个节（默认整个文档）
    
    # 公文用纸一般为A4型纸 (210mm×297mm)
    # 设置页边距
    section.top_margin = Mm(37)      # 天头（上白边）37mm±1mm
    section.left_margin = Mm(28)     # 订口（左白边）28mm±1mm
    
    # 计算右白边和下白边以确保版心尺寸为156mm×225mm
    # A4纸宽度210mm = 左白边28mm + 版心宽度156mm + 右白边26mm
    section.right_margin = Mm(26)    
    # A4纸高度297mm = 上白边37mm + 版心高度225mm + 下白边35mm
    section.bottom_margin = Mm(35)
    
    # 设置页面方向为纵向
    section.orientation = 0  # 0表示纵向，1表示横向
    
    # 设置页眉页脚距离
    section.header_distance = Mm(15)
    section.footer_distance = Mm(15)

def init_styles(doc):
    """初始化公文所需的各种样式"""
    # 标题样式：2号方正小标宋
    if 'Title' not in doc.styles:
        title_style = doc.styles.add_style('Title', WD_STYLE_TYPE.PARAGRAPH)
    else:
        title_style = doc.styles['Title']
    title_style.font.name = 'Times New Roman'
    title_style._element.rPr.rFonts.set(qn('w:eastAsia'), '方正小标宋简体')
    title_style.font.size = Pt(22)  # 2号字对应22磅
    title_style.font.color.rgb = RGBColor(0, 0, 0)  # 黑色
    title_style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_style.paragraph_format.space_after = Pt(18)  # 标题后空一行
    
    # 主送机关样式
    if 'Recipient' not in doc.styles:
        recipient_style = doc.styles.add_style('Recipient', WD_STYLE_TYPE.PARAGRAPH)
    else:
        recipient_style = doc.styles['Recipient']
    recipient_style.font.name = 'Times New Roman'
    recipient_style._element.rPr.rFonts.set(qn('w:eastAsia'), '方正仿宋简体')
    recipient_style.font.size = Pt(16)  # 3号字
    recipient_style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    recipient_style.paragraph_format.left_indent = Inches(0)  # 顶格
    recipient_style.paragraph_format.space_after = Pt(18)  # 主送机关后空一行
    
    # 正文样式：3号方正仿宋，行间距固定28磅，首行缩进2字符
    if 'Body Text' not in doc.styles:
        body_style = doc.styles.add_style('Body Text', WD_STYLE_TYPE.PARAGRAPH)
    else:
        body_style = doc.styles['Body Text']
    body_style.font.name = 'Times New Roman'
    body_style._element.rPr.rFonts.set(qn('w:eastAsia'), '方正仿宋简体')
    body_style.font.size = Pt(16)  # 3号字对应16磅
    # 设置首行缩进（2个字符宽，3号字16磅约等于0.56cm，2个字符约等于2*0.56cm）
    body_style.paragraph_format.first_line_indent = Cm(0.74)  # 2字符缩进（约0.74厘米）
    # 设置固定行间距为28磅
    body_style.paragraph_format.line_spacing = Pt(28)
    body_style.paragraph_format.space_after = Pt(0)
    body_style.paragraph_format.space_before = Pt(0)
    
    # 第一层标题样式："一、"，黑体
    if 'Level 1' not in doc.styles:
        level1 = doc.styles.add_style('Level 1', WD_STYLE_TYPE.PARAGRAPH)
    else:
        level1 = doc.styles['Level 1']
    # level1.base_style = doc.styles['Body Text']  # 移除这一行，因为标题不应继承正文的首行缩进
    level1.font.name = 'Times New Roman'
    level1._element.rPr.rFonts.set(qn('w:eastAsia'), '方正黑体简体')
    level1.font.size = Pt(16)  # 3号字
    level1.font.bold = True  # 加粗
    level1.paragraph_format.first_line_indent = None  # 取消首行缩进
    
    # 第二层标题样式："（一）"，楷体
    if 'Level 2' not in doc.styles:
        level2 = doc.styles.add_style('Level 2', WD_STYLE_TYPE.PARAGRAPH)
    else:
        level2 = doc.styles['Level 2']
    # level2.base_style = doc.styles['Body Text']  # 移除这一行，因为标题不应继承正文的首行缩进
    level2.font.name = 'Times New Roman'
    level2._element.rPr.rFonts.set(qn('w:eastAsia'), '方正楷体简体')
    level2.font.size = Pt(16)  # 3号字
    level2.font.bold = True  # 加粗
    level2.paragraph_format.first_line_indent = None  # 取消首行缩进
    
    # 第三层标题样式："1."，仿宋
    if 'Level 3' not in doc.styles:
        level3 = doc.styles.add_style('Level 3', WD_STYLE_TYPE.PARAGRAPH)
    else:
        level3 = doc.styles['Level 3']
    # level3.base_style = doc.styles['Body Text']  # 移除这一行，因为标题不应继承正文的首行缩进
    level3.font.name = 'Times New Roman'
    level3._element.rPr.rFonts.set(qn('w:eastAsia'), '方正仿宋简体')
    level3.font.size = Pt(16)  # 3号字
    level3.paragraph_format.first_line_indent = None  # 取消首行缩进
    
    # 第四层标题样式："（1）"，仿宋
    if 'Level 4' not in doc.styles:
        level4 = doc.styles.add_style('Level 4', WD_STYLE_TYPE.PARAGRAPH)
    else:
        level4 = doc.styles['Level 4']
    # level4.base_style = doc.styles['Body Text']  # 移除这一行，因为标题不应继承正文的首行缩进
    level4.font.name = 'Times New Roman'
    level4._element.rPr.rFonts.set(qn('w:eastAsia'), '方正仿宋简体')
    level4.font.size = Pt(16)  # 3号字
    level4.paragraph_format.first_line_indent = None  # 取消首行缩进
    
    return title_style, recipient_style, body_style

def format_title_paragraph(para):
    """优化标题排版，使其符合梯形或菱形排列要求"""
    text = para.text.strip()
    if len(text) <= 15:  # 短标题一行显示
        return
    
    # 尝试按词语拆分，确保回行时词意完整
    words = re.findall(r'[\u4e00-\u9fa5]+|[a-zA-Z0-9]+|[，。,.;；：:]', text)
    if not words:
        return
    
    # 计算最佳分行位置，实现梯形或菱形排列
    total_length = len(text)
    line1_length = min(int(total_length * 0.6), 20)  # 第一行稍长
    current_length = 0
    line1 = []
    
    for word in words:
        current_length += len(word)
        line1.append(word)
        if current_length >= line1_length:
            break
    
    # 剩余部分作为第二行
    line2 = words[len(line1):]
    
    # 重新组合标题，确保分行合理
    if line2:
        para.text = ''.join(line1) + '\n' + ''.join(line2)


def detect_document_structure(doc):
    """检测文档结构，识别标题、主送机关位置"""
    title_index = -1
    recipient_index = -1
    
    for i, para in enumerate(doc.paragraphs):
        text = para.text.strip()
        if not text:
            continue
            
        # 识别标题：通常是文档开头，长度适中且不以冒号结尾
        if title_index == -1 and len(text) > 0 and len(text) < 100 and not text.endswith('：'):
            title_index = i
            continue
            
        # 识别主送机关：标题之后，以冒号结尾
        if title_index != -1 and recipient_index == -1 and text.endswith('：') and len(text) < 100:
            recipient_index = i
            break
    
    # 如果未找到主送机关，默认标题后第二个段落为主送机关
    if title_index != -1 and recipient_index == -1:
        recipient_index = min(title_index + 2, len(doc.paragraphs) - 1)
    
    return title_index, recipient_index


def is_level1_title(text):
    """判断是否为一级标题，如"一、"、"二、"等"""
    # import re  # 删除重复导入
    pattern = r'^[一二三四五六七八九十][、.、]|\d+[、.、]|第\d+条'
    return bool(re.match(pattern, text.strip()))


def is_level2_title(text):
    """判断是否为二级标题，如"（一）"、"（二）"等"""
    # import re  # 删除重复导入
    pattern = r'^（[一二三四五六七八九十\d]+）|^\([一二三四五六七八九十\d]+\)|\d+\.\d+'
    return bool(re.match(pattern, text.strip()))


def is_level3_title(text):
    """判断是否为三级标题，如"1."、"（1）"等"""
    # import re  # 删除重复导入
    pattern = r'^\d+\.|\d+\.\d+\.\d+|（\d+）|^\(\d+\)'
    return bool(re.match(pattern, text.strip()))

def format_government_document(input_path):
    """将文档格式化为政府公文标准格式，返回处理结果和信息"""
    try:
        # 打开文档
        doc = Document(input_path)
        
        # 设置页面格式
        set_page_formatting(doc)
        
        # 初始化统计信息
        total_paragraphs = len(doc.paragraphs)
        title_count = 0
        level1_count = 0
        level2_count = 0
        level3_count = 0
        body_count = 0
        
        # 清除所有段落的原有格式
        for para in doc.paragraphs:
            for run in para.runs:
                # 清除所有格式，只保留文本内容
                run.font.bold = None
                run.font.italic = None
                run.font.underline = None
                run.font.strike = None
                run.font.double_strike = None
                run.font.small_caps = None
                run.font.all_caps = None
                run.font.shadow = None
                run.font.hidden = None
                # 设置字体样式
                run.font.name = 'Times New Roman'
                run._element.rPr.rFonts.set(qn('w:eastAsia'), '方正仿宋简体')
                run.font.size = Pt(16)  # 3号字
                run.font.color.rgb = None
            # 清除段落格式
            para.paragraph_format.left_indent = None
            para.paragraph_format.right_indent = None
            para.paragraph_format.first_line_indent = None
            para.paragraph_format.line_spacing = None
            para.paragraph_format.alignment = None
            para.paragraph_format.space_before = None
            para.paragraph_format.space_after = None
        
        # 处理第一行作为主标题（不管内容如何，第一行始终是主标题）
        if len(doc.paragraphs) > 0:
            title_para = doc.paragraphs[0]
            title_count = 1
            
            # 设置标题格式：方正小标宋二号字，居中
            title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in title_para.runs:
                run.font.name = 'Times New Roman'
                run._element.rPr.rFonts.set(qn('w:eastAsia'), '方正小标宋简体')
                run.font.size = Pt(22)  # 二号字
                run.font.color.rgb = RGBColor(0, 0, 0)  # 黑色
        
        # 初始化样式
        title_style, recipient_style, body_style = init_styles(doc)

        # 处理其余段落
        for i, para in enumerate(doc.paragraphs):
            if i == 0:  # 跳过第一行（主标题）
                continue
                
            text = para.text.strip()
            if not text:
                continue

            # 检查是否为各级标题
            if is_level1_title(text):
                level1_count += 1
                # 一级标题：方正黑体，三号字体
                for run in para.runs:
                    run.font.name = 'Times New Roman'
                    run._element.rPr.rFonts.set(qn('w:eastAsia'), '方正黑体简体')
                    run.font.size = Pt(16)  # 3号字
                    run.font.bold = True  # 加粗
                # 一级标题居左对齐，不缩进
                para.paragraph_format.first_line_indent = None
                para.alignment = WD_ALIGN_PARAGRAPH.LEFT
            elif is_level2_title(text):
                level2_count += 1
                # 二级标题：方正楷体，三号字体
                for run in para.runs:
                    run.font.name = 'Times New Roman'
                    run._element.rPr.rFonts.set(qn('w:eastAsia'), '方正楷体简体')
                    run.font.size = Pt(16)  # 3号字
                    run.font.bold = True  # 加粗
                # 二级标题居左对齐，不缩进
                para.paragraph_format.first_line_indent = None
                para.alignment = WD_ALIGN_PARAGRAPH.LEFT
            elif is_level3_title(text):
                level3_count += 1
                # 三级标题：方正仿宋，三号字体，不加粗
                for run in para.runs:
                    run.font.name = 'Times New Roman'
                    run._element.rPr.rFonts.set(qn('w:eastAsia'), '方正仿宋简体')
                    run.font.size = Pt(16)  # 3号字
                    run.font.bold = None  # 确保不加粗
                # 三级标题居左对齐，不缩进
                para.paragraph_format.first_line_indent = None
                para.alignment = WD_ALIGN_PARAGRAPH.LEFT
            else:
                body_count += 1
                # 正文：方正仿宋，三号字体，首行缩进2字符
                for run in para.runs:
                    run.font.name = 'Times New Roman'
                    run._element.rPr.rFonts.set(qn('w:eastAsia'), '方正仿宋简体')
                    run.font.size = Pt(16)  # 3号字
                # 正文段落首行缩进2字符（约0.74厘米）
                para.paragraph_format.first_line_indent = Cm(0.74)
                para.alignment = WD_ALIGN_PARAGRAPH.LEFT

            # 设置段落格式（除标题外）
            if not (is_level1_title(text) or is_level2_title(text) or is_level3_title(text)):
                para.paragraph_format.line_spacing = Pt(28)  # 固定行间距28磅
            else:
                # 标题行间距设置
                para.paragraph_format.line_spacing = Pt(28)
                
            para.paragraph_format.space_after = Pt(0)  # 段后间距为0
            para.paragraph_format.space_before = Pt(0)  # 段前间距为0
        
        # 生成输出文件路径（与源文件同目录）
        dir_path = os.path.dirname(input_path)
        file_name = os.path.basename(input_path)
        name, ext = os.path.splitext(file_name)
        output_path = os.path.join(dir_path, f"{name}_排版后{ext}")
        
        # 如果文件已存在，添加编号
        counter = 1
        while os.path.exists(output_path):
            output_path = os.path.join(dir_path, f"{name}_排版后_{counter}{ext}")
            counter += 1
        
        # 保存处理后的文档
        doc.save(output_path)
        
        # 生成效果报告
        result_info = f"""公文排版完成！
已保存至：{output_path}

处理统计：
- 总段落数：{total_paragraphs}
- 主标题：1个
- 一级标题：{level1_count}个
- 二级标题：{level2_count}个
- 三级标题：{level3_count}个
- 正文段落：{body_count}个

格式应用：
- 主标题：方正小标宋二号字，居中
- 一级标题：方正黑体3号字，居左对齐
- 二级标题：方正楷体3号字，居左对齐
- 三级标题：方正仿宋简体3号字（不加粗），居左对齐
- 正文：方正仿宋简体3号字，首行缩进2字符
- 行间距：固定28磅
- 页边距：天头37mm，订口28mm"""
        
        return True, result_info
    except Exception as e:
        return False, f"处理文档时发生错误：{str(e)}"

def gui_mode():
    """启动图形界面模式"""
    root = tk.Tk()
    root.title("政府公文格式化工具")
    root.geometry("600x400")
    
    # 设置窗口居中
    root.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (root.winfo_width() // 2)
    y = (root.winfo_screenheight() // 2) - (root.winfo_height() // 2)
    root.geometry(f"+{x}+{y}")
    
    def select_file():
        """选择文件"""
        file_path = filedialog.askopenfilename(
            title="选择Word文档",
            filetypes=[("Word文档", "*.docx"), ("所有文件", "*.*")]
        )
        
        if file_path:
            file_path_var.set(file_path)
            
    def start_formatting():
        """开始格式化"""
        input_path = file_path_var.get()
        if not input_path:
            messagebox.showwarning("警告", "请选择要处理的文件")
            return
        
        if not os.path.exists(input_path):
            messagebox.showerror("错误", "指定的文件不存在")
            return
        
        # 更新最近使用的目录
        update_recent_dirs(input_path)
        
        # 开始处理
        success, message = format_government_document(input_path)
        
        if success:
            messagebox.showinfo("处理完成", message)
        else:
            messagebox.showerror("处理失败", message)
    
    # 文件路径变量
    file_path_var = tk.StringVar()
    
    # 创建界面元素
    title_label = tk.Label(root, text="政府公文格式化工具", font=("Arial", 16))
    title_label.pack(pady=20)
    
    desc_label = tk.Label(root, text="将文档格式化为标准政府公文格式", font=("Arial", 10))
    desc_label.pack()
    
    # 文件选择框架
    file_frame = tk.Frame(root)
    file_frame.pack(pady=30, padx=20, fill="x")
    
    file_label = tk.Label(file_frame, text="选择文件:")
    file_label.pack(anchor="w")
    
    file_entry = tk.Entry(file_frame, textvariable=file_path_var, width=50)
    file_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
    
    browse_btn = tk.Button(file_frame, text="浏览", command=select_file)
    browse_btn.pack(side="right")
    
    # 处理按钮
    process_btn = tk.Button(root, text="开始格式化", command=start_formatting, bg="#4CAF50", fg="white", height=2, width=20)
    process_btn.pack(pady=20)
    
    # 说明信息
    info_label = tk.Label(root, text="支持格式：.docx文件\n输出：与原文件同目录，文件名后缀为'_排版后'", justify="left")
    info_label.pack(pady=10)
    
    root.mainloop()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='政府公文格式化工具')
    parser.add_argument('input_path', nargs='?', help='输入的Word文档路径')
    parser.add_argument('--gui', action='store_true', help='启动图形界面模式')
    
    args = parser.parse_args()
    
    if args.gui:
        gui_mode()
    elif args.input_path:
        success, message = format_government_document(args.input_path)
        print(message)
    else:
        print("政府公文格式化工具")
        print("使用方法：")
        print("  直接运行: python gov_document_formatter.py")
        print("  或带参数: python gov_document_formatter.py <文档路径>")
        print("\n如需处理文档，请提供文档路径作为参数。")
        print("  GUI模式: 运行 python gov_document_formatter.py --gui 启动图形界面")
        print("\n注意：需要安装python-docx库，可通过pip install python-docx安装")
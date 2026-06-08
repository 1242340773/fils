"""
生成 Word 版使用文档
"""

from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
import os


def add_styled_heading(doc, text, level=1):
    """添加带样式的标题"""
    heading = doc.add_heading(text, level=level)
    for run in heading.runs:
        run.font.color.rgb = RGBColor(0x1E, 0x3A, 0x5F)  # 深蓝灰色


def add_styled_paragraph(doc, text, bold=False, italic=False, size=11, color=None):
    """添加带样式的段落"""
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    if color:
        run.font.color.rgb = color
    return p


def add_bullet_list(doc, items, indent_level=0):
    """添加无序列表"""
    for item in items:
        p = doc.add_paragraph(item, style='List Bullet')
        p.paragraph_format.left_indent = Cm(1.5 + indent_level * 1.0)


def add_numbered_list(doc, items):
    """添加有序列表"""
    for i, item in enumerate(items, 1):
        p = doc.add_paragraph(f"{i}. {item}")
        p.paragraph_format.left_indent = Cm(1.5)


def add_table(doc, headers, rows, col_widths=None):
    """添加表格"""
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = 'Light Shading Accent 1'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # 表头
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = header
        for paragraph in cell.paragraphs:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in paragraph.runs:
                run.bold = True

    # 数据行
    for row_idx, row_data in enumerate(rows, 1):
        for col_idx, cell_text in enumerate(row_data):
            table.rows[row_idx].cells[col_idx].text = str(cell_text)

    # 列宽
    if col_widths:
        for row in table.rows:
            for idx, width in enumerate(col_widths):
                row.cells[idx].width = Cm(width)

    return table


def generate_doc():
    """生成 Word 文档"""
    doc = Document()

    # 设置默认字体
    style = doc.styles['Normal']
    style.font.name = 'Microsoft YaHei UI'
    style.font.size = Pt(11)
    style.paragraph_format.space_after = Pt(6)

    # 页边距
    for section in doc.sections:
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.5)

    # ========== 封面 ==========
    doc.add_paragraph()
    doc.add_paragraph()
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("快捷文件夹打开器")
    run.bold = True
    run.font.size = Pt(28)
    run.font.color.rgb = RGBColor(0x25, 0x63, 0xEB)  # 主题蓝

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run("使用文档")
    run.font.size = Pt(20)
    run.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    doc.add_paragraph()
    doc.add_paragraph()

    # 版本信息
    info_items = [
        "版本：v1.0",
        "日期：2026-06-04",
        "适用系统：Windows / macOS / Linux"
    ]
    for item in info_items:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(item)
        run.font.size = Pt(12)
        run.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)

    doc.add_page_break()

    # ========== 目录（手动） ==========
    add_styled_heading(doc, "目  录", level=1)
    toc_items = [
        "1. 功能特点",
        "2. 安装与运行",
        "3. 使用说明",
        "   3.1 添加文件夹",
        "   3.2 打开文件夹",
        "   3.3 复制路径",
        "   3.4 搜索文件夹",
        "   3.5 编辑备注",
        "   3.6 删除文件夹",
        "4. 文件说明",
        "5. 日志系统",
        "6. 打包指南",
        "7. 常见问题",
        "8. 技术栈"
    ]
    for item in toc_items:
        p = doc.add_paragraph(item)
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(4)
        if item.startswith("   "):
            p.paragraph_format.left_indent = Cm(1.5)

    doc.add_page_break()

    # ========== 1. 功能特点 ==========
    add_styled_heading(doc, "1. 功能特点", level=1)

    features = [
        ("🎨 现代美观 UI", "表格布局、圆角卡片、统一配色"),
        ("📁 快速添加", "一键添加常用文件夹路径"),
        ("📝 自定义备注", "为每个文件夹添加个性化备注名称"),
        ("🔍 模糊搜索", "实时搜索备注名称，快速定位目标"),
        ("🖱️ 双击打开", "双击列表项直接打开文件夹"),
        ("📋 右键菜单", "打开文件夹 / 复制路径 / 编辑备注 / 删除"),
        ("⚠️ 重复校验", "自动检测路径和备注重复，避免重复添加"),
        ("💾 自动保存", "数据持久化，下次打开自动加载"),
        ("📊 操作日志", "自动记录运行日志，便于排查问题")
    ]
    for title_text, desc in features:
        p = doc.add_paragraph()
        run = p.add_run(title_text + "  ")
        run.bold = True
        run.font.size = Pt(11)
        run = p.add_run(desc)
        run.font.size = Pt(11)

    doc.add_page_break()

    # ========== 2. 安装与运行 ==========
    add_styled_heading(doc, "2. 安装与运行", level=1)

    add_styled_heading(doc, "方式一：源码运行（开发者）", level=2)
    add_styled_paragraph(doc, "环境要求：Python 3.6 或更高版本", size=11)

    p = doc.add_paragraph()
    run = p.add_run("安装依赖：")
    run.bold = True
    doc.add_paragraph("pip install customtkinter")

    p = doc.add_paragraph()
    run = p.add_run("启动应用：")
    run.bold = True
    doc.add_paragraph("python folder_shortcut_app.py")

    add_styled_heading(doc, "方式二：打包运行（普通用户）", level=2)
    doc.add_paragraph("双击 快捷文件夹.exe 即可运行，无需安装 Python 环境。")

    doc.add_page_break()

    # ========== 3. 使用说明 ==========
    add_styled_heading(doc, "3. 使用说明", level=1)

    # 3.1
    add_styled_heading(doc, "3.1 添加文件夹", level=2)
    add_numbered_list(doc, [
        "点击顶部 \"＋ 添加文件夹\" 按钮",
        "在弹出的系统对话框中选择目标文件夹",
        "输入备注名称（默认自动填入文件夹名称）",
        "点击 \"确定添加\" 完成"
    ])

    add_styled_paragraph(doc, "重复校验：", bold=True, size=11)
    add_bullet_list(doc, [
        "路径重复：如果该路径已存在，会提示并显示已有备注",
        "备注重复：如果备注名称已存在，会提示并显示对应路径"
    ])

    # 3.2
    add_styled_heading(doc, "3.2 打开文件夹", level=2)
    add_bullet_list(doc, [
        "方式一：双击列表中对应的行",
        "方式二：右键点击行，选择 \"📂 打开文件夹\""
    ])

    # 3.3
    add_styled_heading(doc, "3.3 复制路径", level=2)
    doc.add_paragraph("右键点击行，选择 \"📋 复制路径\"，路径会复制到剪贴板，可在文件管理器或命令行中粘贴使用。")

    # 3.4
    add_styled_heading(doc, "3.4 搜索文件夹", level=2)
    doc.add_paragraph("在顶部搜索框输入备注关键词，列表会实时过滤显示匹配结果。点击搜索框右侧的 \"✕\" 按钮可清空搜索并恢复完整列表。")

    # 3.5
    add_styled_heading(doc, "3.5 编辑备注", level=2)
    add_numbered_list(doc, [
        "右键点击行，选择 \"✏️ 编辑备注\"",
        "修改备注名称",
        "点击 \"保存修改\""
    ])

    # 3.6
    add_styled_heading(doc, "3.6 删除文件夹", level=2)
    add_numbered_list(doc, [
        "右键点击行，选择 \"🗑️ 删除\"",
        "确认后即可删除"
    ])

    doc.add_page_break()

    # ========== 4. 文件说明 ==========
    add_styled_heading(doc, "4. 文件说明", level=1)
    add_table(doc,
              ["文件", "说明"],
              [
                  ["folder_shortcut_app.py", "主程序（业务逻辑）"],
                  ["ui_components.py", "UI 组件模块（界面渲染）"],
                  ["logger.py", "日志模块"],
                  ["folders_data.json", "数据文件（自动生成，存储路径和备注）"],
                  ["logs/", "日志目录（自动生成，按日期存储）"],
                  ["快捷文件夹.exe", "打包后的可执行文件"],
                  ["build.bat", "打包脚本"],
                  ["快捷文件夹.ico", "应用图标"]
              ],
              col_widths=[6, 10])

    # ========== 5. 日志系统 ==========
    add_styled_heading(doc, "5. 日志系统", level=1)

    add_styled_heading(doc, "日志位置", level=2)
    doc.add_paragraph("运行程序后，会在 exe 所在目录自动生成：")
    p = doc.add_paragraph()
    run = p.add_run("├── 快捷文件夹.exe\n├── folders_data.json          # 数据持久化文件\n└── logs/                      # 日志目录\n    └── 2026-06-04.log         # 按日期命名的日志文件")
    run.font.name = 'Consolas'
    run.font.size = Pt(10)

    add_styled_heading(doc, "日志规则", level=2)
    add_bullet_list(doc, [
        "首次运行时：自动创建 logs/ 目录",
        "按日期分文件：每天生成一个日志文件（如 2026-06-04.log）",
        "记录内容：仅记录启动信息和异常错误",
        "编码格式：UTF-8"
    ])

    # ========== 6. 打包指南 ==========
    add_styled_heading(doc, "6. 打包指南", level=1)

    add_styled_heading(doc, "手动打包", level=2)
    doc.add_paragraph("在命令行中执行：")
    p = doc.add_paragraph()
    run = p.add_run("pyinstaller --onefile --noconsole --name \"快捷文件夹\" ^\n    --icon=\"快捷文件夹.ico\" ^\n    --add-data \"ui_components.py;.\" ^\n    --add-data \"logger.py;.\" ^\n    --clean folder_shortcut_app.py")
    run.font.name = 'Consolas'
    run.font.size = Pt(9)

    add_styled_heading(doc, "使用打包脚本", level=2)
    doc.add_paragraph("双击 build.bat 即可自动打包（需已安装 PyInstaller）。打包完成后，可执行文件位于 dist\\快捷文件夹.exe，约 29 MB。")

    p = doc.add_paragraph()
    run = p.add_run("提示：")
    run.bold = True
    run.font.color.rgb = RGBColor(0xF5, 0x9E, 0x0B)
    p.add_run("将 exe 复制到任意目录后双击运行，日志和数据文件会在 exe 同目录自动生成。")

    doc.add_page_break()

    # ========== 7. 常见问题 ==========
    add_styled_heading(doc, "7. 常见问题", level=1)

    faqs = [
        ("Q: 为什么双击 exe 没有生成日志文件？",
         "A: 日志文件会在程序首次运行时自动创建，确保 exe 所在目录有写入权限。"),
        ("Q: 数据文件丢失了怎么办？",
         "A: 数据保存在 folders_data.json，请勿手动删除。如果丢失，重新添加文件夹即可。"),
        ("Q: 搜索框没有反应？",
         "A: 搜索功能基于备注名称模糊匹配，确保输入的是已添加的备注关键词。"),
        ("Q: 打包后 exe 体积很大？",
         "A: PyInstaller 单文件打包会将 Python 运行时和所有依赖库打包进一个文件，属于正常现象。")
    ]
    for q, a in faqs:
        p = doc.add_paragraph()
        run = p.add_run(q)
        run.bold = True
        run.font.size = Pt(11)
        p = doc.add_paragraph(a)
        p.paragraph_format.space_after = Pt(12)

    # ========== 8. 技术栈 ==========
    add_styled_heading(doc, "8. 技术栈", level=1)
    add_table(doc,
              ["组件", "说明"],
              [
                  ["CustomTkinter", "现代化 UI 框架（基于 tkinter）"],
                  ["ttk.Treeview", "表格组件（列对齐、排序、滚动）"],
                  ["JSON", "本地数据持久化"],
                  ["logging", "Python 标准日志模块"],
                  ["PyInstaller", "打包工具"]
              ],
              col_widths=[5, 11])

    # ========== 页脚 ==========
    doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("— 文档结束 —")
    run.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)
    run.font.size = Pt(10)
    run.italic = True

    # 保存
    output_path = os.path.join(os.path.dirname(__file__), "快捷文件夹使用文档.docx")
    doc.save(output_path)
    print(f"✅ Word 文档已生成: {output_path}")


if __name__ == "__main__":
    generate_doc()

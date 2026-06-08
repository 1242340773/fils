"""
UI组件模块 - 快捷文件夹打开器
包含所有界面组件和样式定义
负责应用的视觉呈现和用户交互界面管理
"""

# 导入CustomTkinter库，用于创建现代化圆角GUI组件
import customtkinter as ctk
# 导入tkinter的文件对话框和消息框组件
from tkinter import filedialog, messagebox
# 导入tkinter核心和ttk主题组件
import tkinter as tk
from tkinter import ttk
# 导入操作系统接口模块，用于路径操作
import os
# 导入日期时间模块，用于时间显示
from datetime import datetime


class FolderAppUI:
    """快捷文件夹应用UI类 - 管理所有界面元素、布局和样式"""
    
    def __init__(self, app_instance):
        """
        初始化UI组件类
        参数 app_instance: 主应用实例（FolderShortcutApp对象），用于回调业务方法
        """
        # 保存主应用实例的引用，用于调用业务逻辑方法
        self.app = app_instance
        
        # 配色方案字典 - 定义整个应用的色彩系统，优化对比度
        self.colors = {
            'primary': '#2563eb',          # 主色：腾讯蓝，用于主要按钮和高亮
            'primary_hover': '#1d4ed8',    # 主色悬停态：深蓝色
            'secondary': '#7c3aed',        # 辅助色：紫色，用于编辑操作
            'success': '#10b981',          # 成功色：绿色（预留）
            'danger': '#ef4444',           # 危险色：红色，用于删除按钮
            'warning': '#f59e0b',          # 警告色：橙色（预留）
            'bg': '#f1f5f9',               # 背景色：浅灰蓝，主窗口背景
            'card': '#ffffff',             # 卡片色：纯白，内容区域背景
            'header_bg': '#e2e8f0',        # 表头背景：灰色，列表表头使用
            'header_text': '#475569',      # 表头文字：深灰，确保可读性
            'text': '#0f172a',             # 主文字色：深蓝黑，最高对比度
            'text_secondary': '#475569',   # 次要文字：中灰色
            'text_muted': '#64748b',       # 弱化文字：浅灰，提示信息
            'border': '#cbd5e1',           # 边框色：浅灰蓝
            'hover': '#e2e8f0',            # 悬停背景：浅灰色
            'search_bg': '#ffffff',        # 搜索框背景：白色
            'search_border': '#94a3b8'     # 搜索框边框：中灰色
        }
        
        # UI组件引用 - 保存重要组件对象引用，用于后续动态更新
        self.tree = None                # ttk.Treeview表格，用于显示文件夹列表
        self._row_data = []             # 表格行数据映射：[显示索引] → (folder字典, original_index)
        self.stats_label = None         # 顶部统计信息标签（显示文件夹数量）
        self.status_label = None        # 底部状态栏标签
        self.search_entry = None        # 搜索输入框组件
        
    def setup_ui(self):
        """设置完整UI - 按顺序调用各个创建方法构建界面"""
        # 创建主布局框架和窗口设置
        self.create_main_layout()
        # 创建顶部导航栏（Logo、标题、统计）
        self.create_navbar()
        # 创建工具栏（操作按钮和搜索框）
        self.create_toolbar()
        # 创建内容区域（文件夹列表）
        self.create_content_area()
        # 创建底部状态栏
        self.create_statusbar()
        
    def create_main_layout(self):
        """创建主布局 - 设置窗口属性和主框架网格"""
        # 设置窗口标题栏文字
        self.app.app.title("快捷文件夹")
        # 设置窗口初始大小：宽度900像素，高度600像素
        self.app.app.geometry("900x600")
        # 设置窗口最小尺寸：宽度720像素，高度480像素
        self.app.app.minsize(720, 480)
        
        # 配置主窗口网格布局：第0行可扩展（垂直方向）
        self.app.app.grid_rowconfigure(0, weight=1)
        # 配置主窗口网格布局：第0列可扩展（水平方向）
        self.app.app.grid_columnconfigure(0, weight=1)
        
        # 创建主框架容器，使用背景色，无圆角
        self.main_frame = ctk.CTkFrame(self.app.app, fg_color=self.colors['bg'], corner_radius=0)
        # 将主框架放置在网格中，sticky="nsew"表示四向拉伸填满
        self.main_frame.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        # 配置主框架的网格
        self.main_frame.grid_rowconfigure(0, weight=1)
        self.main_frame.grid_columnconfigure(0, weight=1)
        
    def create_navbar(self):
        """创建顶部导航栏 - 显示Logo、应用标题和文件夹统计信息"""
        # 创建导航栏Frame容器，白色背景，高度60px，无圆角
        navbar = ctk.CTkFrame(self.main_frame, fg_color=self.colors['card'], corner_radius=0, height=60)
        # 使用pack布局，填充X轴
        navbar.pack(fill="x", padx=0, pady=0)
        navbar.pack_propagate(False)  # 固定高度60px
        
        # 导航栏内部使用pack布局，更简单可靠
        # 创建Logo和标题容器Frame，透明背景
        logo_frame = ctk.CTkFrame(navbar, fg_color="transparent")
        logo_frame.pack(side="left", padx=30, pady=10)
        
        # 创建Logo标签，显示文件夹emoji图标
        logo_label = ctk.CTkLabel(logo_frame, text="📁", font=("Segoe UI Emoji", 28))
        logo_label.pack(side="left", padx=(0, 10))
        
        # 创建应用标题标签
        title_label = ctk.CTkLabel(logo_frame, 
                                   text="快捷文件夹",
                                   font=("Microsoft YaHei UI", 20, "bold"),
                                   text_color=self.colors['text'])
        title_label.pack(side="left")
        
        # 创建右侧统计信息标签
        self.stats_label = ctk.CTkLabel(navbar,
                                       text="0 个文件夹",
                                       font=("Microsoft YaHei UI", 13),
                                       text_color=self.colors['text_secondary'])
        self.stats_label.pack(side="right", padx=30)
        
    def create_toolbar(self):
        """创建工具栏 - 包含操作按钮（添加、删除）和搜索框"""
        # 创建工具栏Frame，使用背景色，固定高度50px
        toolbar = ctk.CTkFrame(self.main_frame, fg_color=self.colors['bg'], height=50)
        # 使用pack布局，填充X轴，紧凑上下边距
        toolbar.pack(fill="x", padx=30, pady=(2, 2))
        toolbar.pack_propagate(False)  # 固定高度50px，避免被撑高
        
        # 创建左侧按钮容器Frame，透明背景，使用pack布局
        left_buttons = ctk.CTkFrame(toolbar, fg_color="transparent")
        left_buttons.pack(side="left", padx=0)
        
        # 创建"添加文件夹"按钮，主色蓝色背景，白色文字
        add_btn = ctk.CTkButton(left_buttons,
                               text="＋ 添加文件夹",
                               font=("Microsoft YaHei UI", 13, "bold"),  # 13号加粗字体
                               fg_color=self.colors['primary'],  # 前景色（背景）为主色蓝
                               hover_color=self.colors['primary_hover'],  # 悬停时变为深蓝色
                               text_color="white",  # 文字颜色为白色
                               corner_radius=10,  # 圆角半径10px
                               height=36,  # 高度36px
                               width=150,  # 宽度150px
                               command=self.app.add_folder)  # 点击回调主应用的add_folder方法
        # 使用pack布局在左侧
        add_btn.pack(side="left")
        
        # # 创建"删除"按钮，透明背景，红色边框和文字
        # delete_btn = ctk.CTkButton(left_buttons,
        #                           text="✕ 删除",
        #                           font=("Microsoft YaHei UI", 13, "bold"),
        #                           fg_color="transparent",  # 透明背景
        #                           hover_color=self.colors['hover'],  # 悬停时显示浅灰背景
        #                           text_color=self.colors['danger'],  # 文字为红色
        #                           border_width=2,  # 边框宽度2px
        #                           border_color=self.colors['danger'],  # 边框颜色为红色
        #                           corner_radius=10,  # 圆角10px
        #                           height=36,  # 高度36px
        #                           width=110,  # 宽度110px
        #                           command=self.app.on_delete_selected)  # 点击回调提示方法
        # 使用pack布局，左边距10px
        # delete_btn.pack(side="left", padx=(10, 0))  # 删除按钮已注释
                
        # 创建弹性空白Frame，用于推开左右两侧元素
        spacer = ctk.CTkFrame(toolbar, fg_color="transparent")
        spacer.pack(side="left", fill="x", expand=True)
                
        # 创建右侧容器Frame，包含搜索框和刷新按钮，透明背景
        right_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        right_frame.pack(side="right")
        
        # 创建搜索框容器Frame，白色背景，圆角10px，带边框
        search_container = ctk.CTkFrame(right_frame, 
                                       fg_color=self.colors['search_bg'],  # 白色背景
                                       corner_radius=10,  # 圆角10px
                                       border_width=2,  # 边框宽度2px
                                       border_color=self.colors['search_border'],  # 中灰色边框
                                       height=36,  # 高度36px
                                       width=220)  # 宽度220px
        # 使用pack布局在左侧，右边距10px
        search_container.pack(side="left", padx=(0, 10))
        # 禁止容器自动调整大小（固定高度36px）
        search_container.pack_propagate(False)
        
        # 创建搜索输入框，无边框（使用容器的边框），透明背景
        self.search_entry = ctk.CTkEntry(search_container,
                                        font=("Microsoft YaHei UI", 12),  # 12号字体
                                        corner_radius=0,  # 无圆角（使用容器圆角）
                                        height=32,  # 高度32px
                                        border_width=0,  # 无边框
                                        fg_color="transparent",  # 透明背景
                                        placeholder_text="🔍 搜索备注名称...")  # 占位提示文本
        # 使用pack布局，填充整个可用空间，左侧内边距10px，上下2px
        self.search_entry.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=2)
        # 绑定键盘释放事件到on_search方法，实现实时搜索
        self.search_entry.bind('<KeyRelease>', self.on_search)
        
        # 创建清空搜索按钮，放在搜索框内部右侧
        clear_btn = ctk.CTkButton(search_container,
                                 text="✕",  # 显示X符号
                                 font=("Microsoft YaHei UI", 11),  # 11号字体
                                 fg_color="transparent",  # 透明背景
                                 hover_color=self.colors['hover'],  # 悬停时浅灰背景
                                 text_color=self.colors['text_muted'],  # 浅灰色文字
                                 corner_radius=0,  # 无圆角
                                 height=32,  # 高度32px
                                 width=28,  # 宽度28px
                                 command=self.clear_search)  # 点击清空搜索框
        # 使用pack布局在右侧，左边距4px，上下2px
        clear_btn.pack(side="right", padx=(0, 4), pady=2)
        
        # 创建刷新按钮，透明背景带边框
        refresh_btn = ctk.CTkButton(right_frame,
                                   text="↻",  # 刷新图标
                                   font=("Microsoft YaHei UI", 14),  # 14号字体
                                   fg_color="transparent",  # 透明背景
                                   hover_color=self.colors['hover'],  # 悬停时浅灰背景
                                   text_color=self.colors['text_secondary'],  # 中灰色文字
                                   border_width=2,  # 边框宽度2px
                                   border_color=self.colors['border'],  # 浅灰蓝边框
                                   corner_radius=10,  # 圆角10px
                                   height=36,  # 高度36px
                                   width=36,  # 宽度36px（正方形）
                                   command=self.app.refresh_list)  # 点击刷新列表
        # 使用pack布局在左侧
        refresh_btn.pack(side="left", padx=(10, 0))
        
    def create_search_bar(self):
        """创建搜索栏（旧版本，已废弃，搜索框已整合到工具栏）"""
        # 创建搜索栏Frame，使用背景色，高度50px
        search_frame = ctk.CTkFrame(self.main_frame, fg_color=self.colors['bg'], height=50)
        # 放置在主框架第2行，水平拉伸，左右边距30px，上边距0下边距10px
        search_frame.grid(row=2, column=0, sticky="ew", padx=30, pady=(0, 10))
        # 配置第1列可扩展
        search_frame.grid_columnconfigure(1, weight=1)
        
        # 创建搜索图标标签，显示放大镜emoji
        search_icon = ctk.CTkLabel(search_frame, 
                                  text="🔍",
                                  font=("Segoe UI Emoji", 18))
        # 放置在第0列，右边距10px
        search_icon.grid(row=0, column=0, padx=(0, 10))
        
        # 创建搜索输入框，带边框和圆角
        self.search_entry = ctk.CTkEntry(search_frame,
                                        font=("Microsoft YaHei UI", 13),
                                        corner_radius=10,
                                        height=40,
                                        border_width=2,
                                        border_color=self.colors['search_border'],
                                        fg_color=self.colors['search_bg'],
                                        placeholder_text="输入备注名称进行模糊搜索...")
        # 放置在第1列，水平拉伸，右边距10px
        self.search_entry.grid(row=0, column=1, sticky="ew", padx=(0, 10))
        # 绑定键盘释放事件到搜索方法
        self.search_entry.bind('<KeyRelease>', self.on_search)
        
        # 创建清空按钮
        clear_btn = ctk.CTkButton(search_frame,
                                 text="✕",
                                 font=("Microsoft YaHei UI", 12),
                                 fg_color="transparent",
                                 hover_color=self.colors['hover'],
                                 text_color=self.colors['text_muted'],
                                 corner_radius=8,
                                 height=30,
                                 width=30,
                                 command=self.clear_search)
        # 放置在第2列
        clear_btn.grid(row=0, column=2)
        
    def create_content_area(self):
        """创建内容区域 - 使用ttk.Treeview表格显示文件夹列表，天然列对齐"""
        # 创建内容框架，使用背景色，无圆角
        content_frame = ctk.CTkFrame(self.main_frame, fg_color=self.colors['bg'], corner_radius=0)
        content_frame.pack(fill="both", expand=True, padx=30, pady=(0, 10))
        
        # 创建列表卡片容器，白色背景，圆角16px
        card = ctk.CTkFrame(content_frame, 
                           fg_color=self.colors['card'],
                           corner_radius=16,
                           border_width=0)
        card.pack(fill="both", expand=True)
        
        # 表格容器Frame（tk原生Frame用于承载Treeview）
        tree_frame = tk.Frame(card, bg=self.colors['card'], highlightthickness=0)
        tree_frame.pack(fill="both", expand=True, padx=8, pady=8)
        
        # 配置ttk Treeview样式，clam主题提供完整颜色定制能力
        style = ttk.Style()
        style.theme_use('clam')
        
        # 剥离Treeview的凹陷边框布局，只保留内容区域
        style.layout("FolderTable.Treeview", [
            ('Treeview.treearea', {'sticky': 'nswe'})
        ])
        
        style.configure("FolderTable.Treeview",
                        background=self.colors['card'],
                        foreground=self.colors['text'],
                        rowheight=42,
                        fieldbackground=self.colors['card'],
                        font=("Microsoft YaHei UI", 11),
                        borderwidth=0,
                        relief="flat")
        
        style.configure("FolderTable.Treeview.Heading",
                        background=self.colors['header_bg'],
                        foreground=self.colors['header_text'],
                        font=("Microsoft YaHei UI", 12, "bold"),
                        relief="flat",
                        borderwidth=0,
                        padding=(12, 8))
        
        style.map("FolderTable.Treeview.Heading",
                  background=[('active', self.colors['header_bg'])])
        
        style.map("FolderTable.Treeview",
                  background=[('selected', self.colors['primary'])],
                  foreground=[('selected', 'white')])
        
        # 配置交替行颜色tag
        self.tree = ttk.Treeview(tree_frame, columns=('note', 'path', 'time'), 
                                 show='headings', style="FolderTable.Treeview")
        self.tree.tag_configure('evenrow', background=self.colors['card'])
        self.tree.tag_configure('oddrow', background=self.colors['hover'])
        
        # 定义三列表头，统一左对齐
        self.tree.heading('note', text='备注名称', anchor='w')
        self.tree.heading('path', text='文件夹路径', anchor='w')
        self.tree.heading('time', text='添加时间', anchor='w')
        
        # 列宽配置，统一左对齐 + 与表头一致的padding
        self.tree.column('note', width=200, minwidth=100, stretch=True, anchor='w')
        self.tree.column('path', width=420, minwidth=200, stretch=True, anchor='w')
        self.tree.column('time', width=160, minwidth=100, stretch=True, anchor='w')
        
        # 简洁滚动条：调整颜色和扁平度，arrowsize控制整体宽度
        style.configure("Flat.Vertical.TScrollbar",
                        background=self.colors['border'],      # 滑块色
                        troughcolor=self.colors['hover'],      # 滑道色（与卡片区分）
                        arrowcolor=self.colors['hover'],       # 箭头与滑道同色→视觉隐藏
                        relief="flat",
                        borderwidth=0,
                        arrowsize=14)
        style.map("Flat.Vertical.TScrollbar",
                  background=[('active', self.colors['text_muted'])])
        
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical",
                                  command=self.tree.yview,
                                  style="Flat.Vertical.TScrollbar")
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y", padx=(0, 2), pady=2)
        
        # 绑定事件
        self.tree.bind('<Double-1>', self._on_tree_double_click)
        self.tree.bind('<Button-3>', self._on_tree_right_click)
        
    def create_statusbar(self):
        """创建底部状态栏 - 显示操作提示和统计信息"""
        # 创建状态栏Frame，白色背景，高度45px，无圆角
        statusbar = ctk.CTkFrame(self.main_frame, fg_color=self.colors['card'], corner_radius=0, height=45)
        # 使用pack布局，填充X轴，放在最底部
        statusbar.pack(fill="x", side="bottom")
        statusbar.pack_propagate(False)  # 固定高度45px
        
        # 创建状态栏标签，显示文件夹数量和操作提示
        self.status_label = ctk.CTkLabel(statusbar,
                                        text="共 0 个文件夹  ·  双击打开  ·  右键更多操作",
                                        font=("Microsoft YaHei UI", 11),
                                        text_color=self.colors['text_muted'])  # 使用弱化文字色
        # 使用pack布局在左侧，左边距30px
        self.status_label.pack(side="left", padx=30)
        
    def create_folder_item(self, index, folder, original_index):
        """
        向Treeview表格插入一行文件夹数据
        参数 index: 显示索引（用于斑马纹tag和行数据映射）
        参数 folder: 文件夹数据字典（包含note、path、created_at）
        参数 original_index: 原始数据索引（用于编辑和删除操作）
        """
        # 根据索引奇偶性选择斑马纹tag
        row_tag = 'evenrow' if index % 2 == 0 else 'oddrow'
        # 插入行到Treeview，iid使用字符串形式的索引
        self.tree.insert('', 'end', iid=str(index),
                         values=(folder['note'], folder['path'], folder['created_at']),
                         tags=(row_tag,))
        # 记录行数据映射，供双击/右键事件查找
        self._row_data.append((folder, original_index))
        
    def on_search(self, event=None):
        """搜索事件处理 - 当用户在搜索框输入时触发"""
        # 获取搜索框文本，去除首尾空格并转为小写
        search_text = self.search_entry.get().strip().lower()
        # 调用主应用的过滤方法
        self.app.filter_folders(search_text)
        
    def clear_search(self):
        """清空搜索框并显示完整列表"""
        # 删除搜索框中的所有文本（从0到end）
        self.search_entry.delete(0, "end")
        # 调用过滤方法，传入空字符串以显示完整列表
        self.app.filter_folders("")
        
    def update_stats(self, total_count, display_count=None):
        """
        更新统计信息显示
        参数 total_count: 文件夹总数量
        参数 display_count: 当前显示数量（搜索时使用，None表示显示全部）
        """
        # 如果有显示数量且不等于总数量（搜索状态）
        if display_count is not None and display_count != total_count:
            # 更新顶部统计标签，格式："显示数量/总数量 个文件夹"
            self.stats_label.configure(text=f"{display_count}/{total_count} 个文件夹")
            # 更新底部状态栏，格式："显示 显示数量/总数量 个文件夹 · 操作提示"
            self.status_label.configure(text=f"显示 {display_count}/{total_count} 个文件夹  ·  双击打开  ·  右键更多操作")
        else:
            # 非搜索状态，显示总数量
            # 更新顶部统计标签，格式："总数量 个文件夹"
            self.stats_label.configure(text=f"{total_count} 个文件夹")
            # 更新底部状态栏，格式："共 总数量 个文件夹 · 操作提示"
            self.status_label.configure(text=f"共 {total_count} 个文件夹  ·  双击打开  ·  右键更多操作")
        
    def clear_list(self):
        """清空Treeview表格中的所有数据行"""
        # 删除Treeview中所有行
        for item in self.tree.get_children():
            self.tree.delete(item)
        # 清空行数据映射列表
        self._row_data = []

    def _on_tree_double_click(self, event):
        """Treeview双击事件 - 打开选中行的文件夹"""
        iid = self.tree.identify_row(event.y)
        if not iid:
            return
        idx = int(iid)
        if idx < len(self._row_data):
            folder, _ = self._row_data[idx]
            self.app.open_folder(folder['path'])

    def _on_tree_right_click(self, event):
        """Treeview右键事件 - 显示上下文菜单"""
        iid = self.tree.identify_row(event.y)
        if not iid:
            return
        # 选中被点击的行
        self.tree.selection_set(iid)
        idx = int(iid)
        if idx >= len(self._row_data):
            return
        folder, original_idx = self._row_data[idx]

        # 创建右键菜单
        menu = tk.Menu(self.app.app, tearoff=False,
                       bg=self.colors['card'], fg=self.colors['text'],
                       activebackground=self.colors['primary'], activeforeground='white',
                       font=("Microsoft YaHei UI", 11), relief="flat", bd=1)
        menu.add_command(label="打开文件夹",
                         command=lambda p=folder['path']: self.app.open_folder(p))
        menu.add_command(label="复制路径",
                         command=lambda p=folder['path']: self.app.copy_path(p))
        menu.add_separator()
        menu.add_command(label="编辑    ",
                         command=lambda idx=original_idx: self.app.show_edit_dialog(idx))
        menu.add_command(label="删除    ",
                         command=lambda idx=original_idx: self.app.delete_folder(idx))
        menu.post(event.x_root, event.y_root)


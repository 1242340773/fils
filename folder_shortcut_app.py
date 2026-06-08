"""
快捷文件夹打开器 - 主程序
使用CustomTkinter实现现代化UI
功能：管理常用文件夹路径，支持快速打开、添加备注、模糊搜索
"""

# 导入CustomTkinter库，用于创建现代化GUI界面
import customtkinter as ctk
# 导入tkinter的文件对话框和消息框
from tkinter import filedialog, messagebox
# 导入JSON处理模块，用于数据持久化
import json
# 导入操作系统接口模块
import sys
import os
# 导入子进程模块，用于跨平台打开文件夹
import subprocess
# 导入平台模块，用于判断操作系统类型
import platform
# 导入日期时间模块，用于记录添加时间
from datetime import datetime
# 从UI组件模块导入FolderAppUI类
from ui_components import FolderAppUI
# 导入日志模块
from logger import setup_logger


def _get_base_dir():
    """获取基础目录：打包后为exe所在目录，开发时为脚本所在目录"""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    else:
        return os.path.dirname(os.path.abspath(__file__))


class FolderShortcutApp:
    """快捷文件夹应用主类，负责业务逻辑和数据处理"""
    
    def __init__(self):
        """初始化应用，创建主窗口和加载数据"""
        # 初始化日志
        self.logger = setup_logger()
        self.logger.info("=" * 40)
        self.logger.info("快捷文件夹打开器 启动")

        # 创建CustomTkinter主窗口实例
        self.app = ctk.CTk()
        
        # 设置应用外观模式为浅色
        ctk.set_appearance_mode("light")
        # 设置默认颜色主题为蓝色
        ctk.set_default_color_theme("blue")
        
        # 初始化文件夹数据列表，存储所有文件夹信息
        self.folders = []
        # 初始化过滤后的文件夹列表，用于搜索功能
        self.filtered_folders = []
        # 标记是否正在搜索状态
        self.is_searching = False
        # 设置数据文件路径，打包后为exe同目录，开发时为脚本同目录
        self.data_file = os.path.join(_get_base_dir(), 'folders_data.json')
        
        # 从JSON文件加载已保存的文件夹数据
        self.load_data()
        
        # 创建UI组件实例，传入当前应用实例
        self.ui = FolderAppUI(self)
        # 调用UI组件的setup_ui方法构建界面
        self.ui.setup_ui()
        
        # 初始刷新列表显示
        self.refresh_list()
        self.logger.info("UI初始化完成，共加载 %d 个文件夹", len(self.folders))
        
    def run(self):
        """运行应用主循环，显示窗口"""
        # 启动Tkinter主事件循环
        self.app.mainloop()
        
    def add_folder(self):
        """添加文件夹：弹出文件夹选择对话框"""
        # 调用系统文件夹选择对话框，返回用户选择的文件夹路径
        folder_path = filedialog.askdirectory(title="选择文件夹")
        # 如果用户选择了文件夹（没有点击取消）
        if folder_path:
            # 显示添加对话框让用户输入备注
            self.show_add_dialog(folder_path)
            
    def show_add_dialog(self, folder_path):
        """
        显示添加对话框让用户输入备注名称
        参数 folder_path: 用户选择的文件夹路径
        """
        # 创建顶层对话框窗口
        dialog = ctk.CTkToplevel(self.app)
        # 设置对话框标题
        dialog.title("添加文件夹")
        # 设置对话框大小：宽550px，高380px
        dialog.geometry("550x380")
        # 设置对话框为当前应用的模态窗口
        dialog.transient(self.app)
        # 抓取所有输入事件，阻止与主窗口交互
        dialog.grab_set()
        
        # 更新窗口以获取准确尺寸
        dialog.update_idletasks()
        # 计算居中显示的X坐标：(屏幕宽度/2) - (窗口宽度/2)
        x = (dialog.winfo_screenwidth() // 2) - 275
        # 计算居中显示的Y坐标：(屏幕高度/2) - (窗口高度/2)
        y = (dialog.winfo_screenheight() // 2) - 190
        # 设置窗口位置为屏幕中央
        dialog.geometry(f"+{x}+{y}")
        
        # 配置对话框网格布局，第1行可扩展
        dialog.grid_rowconfigure(1, weight=1)
        # 配置对话框网格布局，第0列可扩展
        dialog.grid_columnconfigure(0, weight=1)
        
        # 创建顶部标题栏框架，使用主色背景，高度70px
        title_frame = ctk.CTkFrame(dialog, fg_color=self.ui.colors['primary'], corner_radius=0, height=70)
        # 将标题栏放置在第0行，水平拉伸填充
        title_frame.grid(row=0, column=0, sticky="ew")
        
        # 创建标题标签，白色粗体文字
        ctk.CTkLabel(title_frame,
                    text="✚ 添加新文件夹",
                    font=("Microsoft YaHei UI", 18, "bold"),
                    text_color="white").pack(pady=20)
        
        # 创建表单内容框架，透明背景
        form_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        # 将表单框架放置在第1行，填充整个区域，左右边距30px，上下边距25px
        form_frame.grid(row=1, column=0, sticky="nsew", padx=30, pady=25)
        # 配置第0列可扩展
        form_frame.grid_columnconfigure(0, weight=1)
        
        # 创建"文件夹路径"标签
        ctk.CTkLabel(form_frame, 
                    text="文件夹路径：",
                    font=("Microsoft YaHei UI", 12),
                    text_color=self.ui.colors['text_secondary'],
                    anchor="w").grid(row=0, column=0, sticky="w", pady=(0, 8))
        
        # 创建路径显示文本框，只读模式，高度50px
        path_box = ctk.CTkTextbox(form_frame, 
                                 height=50,
                                 corner_radius=8,
                                 font=("Microsoft YaHei UI", 11))
        # 将文本框放置在第1行，水平拉伸，距离下方20px
        path_box.grid(row=1, column=0, sticky="ew", pady=(0, 20))
        # 在文本框中插入文件夹路径文本
        path_box.insert("0.0", folder_path)
        # 设置文本框为禁用状态（只读）
        path_box.configure(state="disabled")
        
        # 创建"备注名称"标签
        ctk.CTkLabel(form_frame, 
                    text="备注名称：",
                    font=("Microsoft YaHei UI", 12),
                    text_color=self.ui.colors['text_secondary'],
                    anchor="w").grid(row=2, column=0, sticky="w", pady=(0, 8))
        
        # 创建备注输入框，带边框，圆角
        note_entry = ctk.CTkEntry(form_frame,
                                 font=("Microsoft YaHei UI", 13),
                                 corner_radius=8,
                                 height=45,
                                 border_width=2,
                                 border_color=self.ui.colors['border'])
        # 将输入框放置在第3行，水平拉伸，距离下方25px
        note_entry.grid(row=3, column=0, sticky="ew", pady=(0, 25))
        
        # 获取文件夹名称作为默认备注
        default_note = os.path.basename(folder_path)
        # 在输入框中插入默认备注文本
        note_entry.insert(0, default_note)
        # 设置输入框获得焦点
        note_entry.focus()
        
        # 创建按钮框架，透明背景
        btn_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        # 将按钮框架放置在第4行，水平拉伸
        btn_frame.grid(row=4, column=0, sticky="ew")
        # 配置第0列和第1列等权重扩展
        btn_frame.grid_columnconfigure((0, 1), weight=1)
        
        # 定义保存备注的内部函数
        def save_note():
            # 获取输入框中的文本并去除首尾空格
            note = note_entry.get().strip()
            # 如果备注为空，显示警告提示
            if not note:
                messagebox.showwarning("提示", "请输入备注名称", parent=dialog)
                return  # 退出函数

            # 校验1：相同路径检查（Windows路径不区分大小写，忽略末尾斜杠差异）
            normalized_new = os.path.normpath(folder_path).lower()
            for existing in self.folders:
                if os.path.normpath(existing['path']).lower() == normalized_new:
                    messagebox.showwarning("路径已存在",
                        f"该路径已在列表中：\n\n"
                        f"📁 路径：{folder_path}\n"
                        f"📝 备注：{existing['note']}",
                        parent=dialog)
                    return

            # 校验2：备注名称不能重复（不区分大小写）
            note_lower = note.lower()
            for existing in self.folders:
                if existing['note'].lower() == note_lower:
                    messagebox.showwarning("备注已存在",
                        f"备注名称 \"{note}\" 已存在于列表中：\n\n"
                        f"📁 路径：{existing['path']}\n"
                        f"📝 备注：{existing['note']}",
                        parent=dialog)
                    return

            # 创建文件夹数据字典，包含路径、备注和创建时间
            folder_data = {
                'path': folder_path,
                'note': note,
                'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            # 将新文件夹数据添加到列表
            self.folders.append(folder_data)
            # 保存数据到JSON文件
            self.save_data()
            # 刷新列表显示
            self.refresh_list()
            # 关闭对话框
            dialog.destroy()
        
        # 创建"确定添加"按钮，主色背景
        ctk.CTkButton(btn_frame,
                     text="确定添加",
                     font=("Microsoft YaHei UI", 13, "bold"),
                     fg_color=self.ui.colors['primary'],
                     hover_color=self.ui.colors['primary_hover'],
                     corner_radius=10,
                     height=45,
                     command=save_note).grid(row=0, column=0, padx=(0, 8), sticky="ew")
        
        # 创建"取消"按钮，透明背景带边框
        ctk.CTkButton(btn_frame,
                     text="取消",
                     font=("Microsoft YaHei UI", 13),
                     fg_color="transparent",
                     hover_color=self.ui.colors['hover'],
                     text_color=self.ui.colors['text_secondary'],
                     border_width=2,
                     border_color=self.ui.colors['border'],
                     corner_radius=10,
                     height=45,
                     command=dialog.destroy).grid(row=0, column=1, padx=(8, 0), sticky="ew")
        
        # 绑定回车键到保存函数，按回车直接保存
        note_entry.bind('<Return>', lambda e: save_note())
        
    def show_edit_dialog(self, item_id):
        """
        显示统一编辑对话框（备注+路径）
        参数 item_id: 要编辑的文件夹在列表中的索引
        """
        if item_id >= len(self.folders):
            return

        item_data = self.folders[item_id]
        old_note = item_data['note']
        old_path = item_data['path']

        dialog = ctk.CTkToplevel(self.app)
        dialog.title("编辑文件夹")
        dialog.geometry("520x310")
        dialog.resizable(False, False)
        dialog.transient(self.app)
        dialog.grab_set()

        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - 260
        y = (dialog.winfo_screenheight() // 2) - 155
        dialog.geometry(f"+{x}+{y}")

        dialog.grid_rowconfigure(1, weight=1)
        dialog.grid_columnconfigure(0, weight=1)

        # 蓝色标题栏
        title_frame = ctk.CTkFrame(dialog, fg_color=self.ui.colors['primary'], corner_radius=0, height=60)
        title_frame.grid(row=0, column=0, sticky="ew")

        ctk.CTkLabel(title_frame,
                    text="✏️ 编辑文件夹信息",
                    font=("Microsoft YaHei UI", 16, "bold"),
                    text_color="white").pack(pady=15)

        # 表单区域
        form_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        form_frame.grid(row=1, column=0, sticky="nsew", padx=25, pady=20)
        form_frame.grid_columnconfigure(0, weight=1)

        # 备注名称
        ctk.CTkLabel(form_frame,
                    text="备注名称：",
                    font=("Microsoft YaHei UI", 11),
                    text_color=self.ui.colors['text_secondary'],
                    anchor="w").grid(row=0, column=0, sticky="w", pady=(0, 5))

        note_entry = ctk.CTkEntry(form_frame,
                                 font=("Microsoft YaHei UI", 12),
                                 corner_radius=8,
                                 height=36,
                                 border_width=2,
                                 border_color=self.ui.colors['border'])
        note_entry.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        note_entry.insert(0, old_note)

        # 路径
        ctk.CTkLabel(form_frame,
                    text="文件夹路径：",
                    font=("Microsoft YaHei UI", 11),
                    text_color=self.ui.colors['text_secondary'],
                    anchor="w").grid(row=2, column=0, sticky="w", pady=(0, 5))

        # 路径输入框 + 浏览按钮
        path_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        path_frame.grid(row=3, column=0, sticky="ew", pady=(0, 15))
        path_frame.grid_columnconfigure(0, weight=1)

        path_entry = ctk.CTkEntry(path_frame,
                                  font=("Microsoft YaHei UI", 12),
                                  corner_radius=8,
                                  height=36,
                                  border_width=2,
                                  border_color=self.ui.colors['border'])
        path_entry.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        path_entry.insert(0, old_path)

        def browse_path():
            path = filedialog.askdirectory(title="选择文件夹")
            if path:
                path_entry.delete(0, "end")
                path_entry.insert(0, path)

        browse_btn = ctk.CTkButton(path_frame,
                                   text="浏览...",
                                   font=("Microsoft YaHei UI", 11),
                                   fg_color=self.ui.colors['primary'],
                                   hover_color=self.ui.colors['primary_hover'],
                                   corner_radius=8,
                                   height=36,
                                   width=70,
                                   command=browse_path)
        browse_btn.grid(row=0, column=1)

        # 按钮区域
        btn_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        btn_frame.grid(row=4, column=0, sticky="ew")
        btn_frame.grid_columnconfigure((0, 1), weight=1)

        def save_changes():
            new_note = note_entry.get().strip()
            new_path = path_entry.get().strip()

            if not new_note:
                messagebox.showwarning("提示", "请输入备注名称", parent=dialog)
                return

            if not new_path:
                messagebox.showwarning("提示", "请选择或输入路径", parent=dialog)
                return

            if not os.path.exists(new_path):
                messagebox.showerror("错误", f"路径不存在：\n{new_path}", parent=dialog)
                return

            # 校验路径是否重复（排除自身）
            normalized_new = os.path.normpath(new_path).lower()
            for i, existing in enumerate(self.folders):
                if i == item_id:
                    continue
                if os.path.normpath(existing['path']).lower() == normalized_new:
                    messagebox.showwarning("路径已存在",
                        f"该路径已在列表中：\n\n"
                        f"📁 路径：{new_path}\n"
                        f"📝 备注：{existing['note']}",
                        parent=dialog)
                    return

            # 校验备注是否重复（排除自身）
            note_lower = new_note.lower()
            for i, existing in enumerate(self.folders):
                if i == item_id:
                    continue
                if existing['note'].lower() == note_lower:
                    messagebox.showwarning("备注已存在",
                        f"备注名称 \"{new_note}\" 已存在于列表中：\n\n"
                        f"📁 路径：{existing['path']}\n"
                        f"📝 备注：{existing['note']}",
                        parent=dialog)
                    return

            # 保存修改
            changes = []
            if self.folders[item_id]['note'] != new_note:
                changes.append(f"备注: \"{self.folders[item_id]['note']}\" → \"{new_note}\"")
                self.folders[item_id]['note'] = new_note

            if self.folders[item_id]['path'] != new_path:
                changes.append(f"路径: \"{self.folders[item_id]['path']}\" → \"{new_path}\"")
                self.folders[item_id]['path'] = new_path

            if changes:
                self.logger.info("编辑文件夹: %s", "; ".join(changes))
                self.save_data()
                self.refresh_list()

            dialog.destroy()

        ctk.CTkButton(btn_frame,
                     text="保存修改",
                     font=("Microsoft YaHei UI", 12, "bold"),
                     fg_color=self.ui.colors['primary'],
                     hover_color=self.ui.colors['primary_hover'],
                     corner_radius=8,
                     height=38,
                     command=save_changes).grid(row=0, column=0, padx=(0, 6), sticky="ew")

        ctk.CTkButton(btn_frame,
                     text="取消",
                     font=("Microsoft YaHei UI", 12),
                     fg_color="transparent",
                     hover_color=self.ui.colors['hover'],
                     text_color=self.ui.colors['text_secondary'],
                     border_width=2,
                     border_color=self.ui.colors['border'],
                     corner_radius=8,
                     height=38,
                     command=dialog.destroy).grid(row=0, column=1, padx=(6, 0), sticky="ew")

        note_entry.focus()
        note_entry.select_range(0, "end")
        
    def delete_folder(self, item_id):
        """
        删除指定索引的文件夹
        参数 item_id: 要删除的文件夹索引
        """
        # 检查索引有效性
        if item_id >= len(self.folders):
            return
            
        # 弹出确认对话框
        if messagebox.askyesno("确认删除", f"确定要删除 '{self.folders[item_id]['note']}' 吗？"):
            # 从列表中删除数据
            self.folders.pop(item_id)
            # 保存到文件
            self.save_data()
            # 刷新显示
            self.refresh_list()
    
    def copy_path(self, path):
        """
        复制文件夹路径到剪贴板
        参数 path: 要复制的文件夹路径
        """
        # 清空剪贴板
        self.app.clipboard_clear()
        # 将路径写入剪贴板
        self.app.clipboard_append(path)
        
        # 保存原始状态文本
        original_text = self.ui.status_label.cget("text")
        # 更新状态栏显示成功提示
        self.ui.status_label.configure(text=f"✓ 路径已复制", text_color="#10b981")
        
        # 定义恢复原始状态的函数
        def restore_status():
            # 恢复原始文本
            self.ui.status_label.configure(text=original_text, text_color=self.ui.colors['text_muted'])
        
        # 2秒后（2000毫秒）自动恢复原始状态
        self.app.after(2000, restore_status)
            
    def on_delete_selected(self):
        """响应用户点击删除按钮，提示使用右键菜单删除"""
        messagebox.showinfo("提示", "请右键点击要删除的文件夹，然后选择'删除'")
            
    def open_folder(self, folder_path):
        """
        打开指定的文件夹
        参数 folder_path: 要打开的文件夹路径
        """
        # 检查文件夹是否存在
        if not os.path.exists(folder_path):
            self.logger.error("文件夹不存在: \"%s\"", folder_path)
            messagebox.showerror("错误", f"文件夹不存在：\n{folder_path}")
            return
        
        # 根据操作系统类型使用不同命令打开文件夹
        try:
            if platform.system() == 'Windows':
                # Windows使用os.startfile
                os.startfile(folder_path)
            elif platform.system() == 'Darwin':
                # macOS使用open命令
                subprocess.Popen(['open', folder_path])
            else:
                # Linux使用xdg-open命令
                subprocess.Popen(['xdg-open', folder_path])
        except Exception as e:
            # 捕获并显示错误信息
            self.logger.error("打开文件夹失败: \"%s\" 错误: %s", folder_path, str(e))
            messagebox.showerror("错误", f"无法打开文件夹：\n{str(e)}")
            
    def filter_folders(self, search_text):
        """
        根据备注名进行模糊查询过滤
        参数 search_text: 用户输入的搜索文本
        """
        # 如果搜索文本为空
        if not search_text:
            # 取消搜索状态
            self.is_searching = False
            # 清空过滤后的列表
            self.filtered_folders = []
            # 刷新显示完整列表
            self.refresh_list()
            return
        
        # 设置为搜索状态
        self.is_searching = True
        # 过滤文件夹列表，查找备注中包含搜索文本的项（不区分大小写）
        self.filtered_folders = [
            (idx, folder) for idx, folder in enumerate(self.folders)
            if search_text in folder['note'].lower()
        ]
        
        # 刷新过滤后的列表显示
        self.refresh_filtered_list()
        
    def refresh_filtered_list(self):
        """刷新过滤后的列表显示"""
        # 清空UI中的列表容器
        self.ui.clear_list()
        
        # 如果正在搜索
        if self.is_searching:
            # 遍历过滤后的结果
            for display_idx, (original_idx, folder) in enumerate(self.filtered_folders):
                # 创建列表项，传入显示索引、文件夹数据和原始索引
                self.ui.create_folder_item(display_idx, folder, original_idx)
            
            # 更新统计信息：显示 搜索结果数/总数
            self.ui.update_stats(len(self.folders), len(self.filtered_folders))
        else:
            # 非搜索状态，显示完整列表
            for display_idx, folder in enumerate(self.folders):
                # 创建列表项
                self.ui.create_folder_item(display_idx, folder, display_idx)
            
            # 更新统计信息：显示总数
            self.ui.update_stats(len(self.folders))
            
    def refresh_list(self):
        """刷新列表，取消搜索状态并显示完整列表"""
        # 如果正在搜索，先取消搜索
        if self.is_searching:
            # 取消搜索标记
            self.is_searching = False
            # 清空过滤列表
            self.filtered_folders = []
            # 清空搜索框文本
            if hasattr(self.ui, 'search_entry'):
                self.ui.search_entry.delete(0, "end")
        
        # 刷新显示
        self.refresh_filtered_list()
        
    def save_data(self):
        """保存文件夹数据到JSON文件"""
        try:
            # 以写入模式打开JSON文件，使用UTF-8编码
            with open(self.data_file, 'w', encoding='utf-8') as f:
                # 将folders列表转换为JSON格式写入文件，保持中文格式，缩进2空格
                json.dump(self.folders, f, ensure_ascii=False, indent=2)
        except Exception as e:
            # 如果保存失败，显示错误提示
            self.logger.error("保存数据失败: %s", str(e))
            messagebox.showerror("错误", f"保存数据失败：\n{str(e)}")
            
    def load_data(self):
        """从JSON文件加载文件夹数据"""
        # 检查数据文件是否存在
        if os.path.exists(self.data_file):
            try:
                # 以只读模式打开JSON文件，使用UTF-8编码
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    # 从文件读取JSON数据并赋值给folders列表
                    self.folders = json.load(f)
                self.logger.info("加载数据: %s (%d 条记录)", self.data_file, len(self.folders))
            except Exception as e:
                # 如果加载失败，初始化为空列表
                self.logger.error("加载数据失败: %s", str(e))
                self.folders = []
        else:
            # 文件不存在，初始化为空列表
            self.logger.info("数据文件不存在，初始化为空列表")
            self.folders = []


def main():
    """主函数：应用入口点"""
    # 创建应用实例
    app = FolderShortcutApp()
    # 运行应用
    app.run()


if __name__ == "__main__":
    # 当直接运行此脚本时，调用main函数
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
将Qt UI文件转换为Python代码
"""

import sys
import os
from PySide2.QtCore import QFile
from PySide2.QtUiTools import QUiLoader
from PySide2.QtWidgets import QApplication

def convert_ui_to_py(ui_file, py_file):
    """将UI文件转换为Python代码"""
    try:
        # 创建应用实例（不需要显示）
        app = QApplication.instance()
        if not app:
            app = QApplication(sys.argv)
        
        # 加载UI文件
        loader = QUiLoader()
        file = QFile(ui_file)
        
        if not file.open(QFile.ReadOnly):
            print(f"错误：无法打开UI文件 {ui_file}")
            return False
            
        ui = loader.load(file)
        file.close()
        
        if not ui:
            print(f"错误：无法加载UI文件 {ui_file}")
            return False
            
        print(f"成功加载UI文件: {ui_file}")
        
        
        # 尝试找到pyside2-uic
        import subprocess
        import shutil
        
        # 查找pyside2-uic
        uic_path = None
        possible_paths = [
            "pyside2-uic",
            "pyside2-uic.exe",
            os.path.join(sys.prefix, "Scripts", "pyside2-uic.exe"),
            os.path.join(sys.prefix, "bin", "pyside2-uic"),
        ]
        
        for path in possible_paths:
            if shutil.which(path):
                uic_path = path
                break
                
        if not uic_path:
            print("错误：找不到pyside2-uic工具")
            print("请确保PySide2已正确安装")
            return False
            
        # 使用pyside2-uic转换文件
        print(f"使用 {uic_path} 转换UI文件...")
        result = subprocess.run([uic_path, ui_file, "-o", py_file], 
                               capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"成功生成Python文件: {py_file}")
            
            # 读取生成的文件并添加printf方法
            with open(py_file, 'r', encoding='utf-8') as f:
                content = f.read()
                
            # 添加printf方法到类定义中
            if 'class Ui_MainWindow(object):' in content:
                # 找到类定义的结束位置
                class_end = content.find('    # retranslateUi')
                
                if class_end != -1:
                    # 在retranslateUi方法前添加printf方法
                    printf_method = '''
    # 消息框显示函数
    def printf(self, mes):
        self.textBrowser.append(mes)  # 在指定的区域显示提示信息
        self.cursot = self.textBrowser.textCursor()
        self.textBrowser.moveCursor(self.cursot.End)
'''
                    
                    new_content = content[:class_end] + printf_method + content[class_end:]
                    
                    # 写回文件
                    with open(py_file, 'w', encoding='utf-8') as f:
                        f.write(new_content)
                        
                    print("已添加printf方法到生成的Python文件")
            
            return True
        else:
            print(f"转换失败: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"转换过程中发生错误: {str(e)}")
        return False

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("用法: python convert_ui.py <input.ui> <output.py>")
        sys.exit(1)
        
    ui_file = sys.argv[1]
    py_file = sys.argv[2]
    
    if not os.path.exists(ui_file):
        print(f"错误：UI文件不存在 {ui_file}")
        sys.exit(1)
        
    if convert_ui_to_py(ui_file, py_file):
        print("转换完成！")
        sys.exit(0)
    else:
        print("转换失败！")
        sys.exit(1)

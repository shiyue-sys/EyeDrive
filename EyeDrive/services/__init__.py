"""业务服务层

把"无 UI 依赖、可被多处复用、未来可能改成 API 服务"的逻辑放在这里。
比如 Excel/PDF 导出、未来的报表模板等。

未来 Android 化时这一层可以直接复用为后端 service 层。
"""
from .exporter import export_excel, export_pdf

__all__ = ["export_excel", "export_pdf"]

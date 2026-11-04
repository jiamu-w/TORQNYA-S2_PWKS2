"""账号密码管理的SDK能力说明，不提供凭据CRUD或内部服务转调。

账号管理通过设备菜单和受设备确认的网页完成。
account_service等模块属于内部实现，不能据此宣称为稳定的SDK接口。
应用与系统共享VM/文件系统，未公开接口不等于独立权限沙箱。
"""
REFERENCE_ONLY = True
FIRMWARE_MODULE = None
PUBLIC_SCRIPT_API_AVAILABLE = False
DEVICE_FEATURES = (
    "Account names, usernames, passwords and notes",
    "Folders, rename, move and delete via device management",
    "Unified encrypted web backup and overwrite restore",
)
PUBLIC_SCRIPT_METHODS = ()

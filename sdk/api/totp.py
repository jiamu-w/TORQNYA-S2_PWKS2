"""TOTP主题参考，不提供脚本密钥读取或验证码生成函数。

设备支持账号关联TOTP；配置与显示通过现有账号/网页流程完成。
不要把内部_totp或totp_service当成公开SDK合同。
"""
REFERENCE_ONLY = True
FIRMWARE_MODULE = None
PUBLIC_SCRIPT_API_AVAILABLE = False
SUPPORTED_ACCOUNT_SETTINGS = {
    "algorithms": ("SHA1", "SHA256", "SHA512"),
    "digits": (6, 8),
    "period_seconds": (1, 120),
}
BACKUP_SCOPE = "Only TOTP records referenced by accounts are exported"
PUBLIC_SCRIPT_METHODS = ()

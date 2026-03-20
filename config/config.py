import yaml
import os
from typing import Dict, Any, Union

class ConfigObject:
    def __init__(self, data: Dict[str, Any]):
        for key, value in data.items():
            if isinstance(value, dict):
                setattr(self, key, ConfigObject(value))
            else:
                # 类型校验和转换
                setattr(self, key, self._ensure_type(value))

    @staticmethod
    def _ensure_type(value: Any) -> Union[int, float, str, bool]:
        if isinstance(value, (int, float, str, bool)):
            return value
        try:
            int_val = int(value)
            float_val = float(value)
            return int_val if int_val == float_val else float_val
        except (ValueError, TypeError):
            return value

    def __repr__(self):
        return f"ConfigObject({self.__dict__})"

# 全局配置实例 初始为None，懒加载
_cfg_instance = None

def get_config() -> ConfigObject:
    global _cfg_instance
    # 如果实例未创建，则加载配置文件并初始化
    if _cfg_instance is None:
        _cfg_instance = _load_config()
    return _cfg_instance

def _load_config() -> ConfigObject:
    # 同目录
    config_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "config.yaml"
    )

    if not os.path.exists(config_path):
        raise FileNotFoundError(f"配置文件不存在: {config_path}")

    with open(config_path, "r", encoding="utf-8") as f:
        try:
            raw_config = yaml.safe_load(f)
            if raw_config is None:
                raise ValueError("配置文件为空")
        except yaml.YAMLError as e:
            raise ValueError(f"YAML配置解析错误: {e}") from e

    return ConfigObject(raw_config)

# 对外暴露的便捷变量 访问单例属性值
class _ConfigProxy:
    def __getattr__(self, name):
        return getattr(get_config(), name)

cfg = _ConfigProxy()



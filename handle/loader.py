import os
import yaml
import logging

def load_config(config_path: str = None) -> dict:
    """加载配置文件"""
    if config_path is None:
        # 获取当前脚本所在目录
        current_dir = os.path.dirname(os.path.abspath(__file__))
        # 向上两级到项目根目录
        project_root = os.path.dirname(os.path.dirname(current_dir))
        config_path = os.path.join(project_root, 'config.yaml')
        
        # 如果项目根目录下没有配置文件，尝试在当前目录查找
        if not os.path.exists(config_path):
            config_path = os.path.join(current_dir, '..', 'config.yaml')
    
    try:
        with open(config_path, 'r', encoding='utf-8') as file:
            config = yaml.safe_load(file)
        return config if config else {}
    except FileNotFoundError:
        logging.error(f"配置文件未找到: {config_path}")
        return {}
    except yaml.YAMLError as e:
        logging.error(f"配置文件格式错误: {e}")
        return {}
    except Exception as e:
        logging.error(f"加载配置文件时发生错误: {e}")
        return {}
# 这是动态模块加载器，负责根据配置文件自动加载和实例化系统中的所有功能模块。
import os
import yaml
import importlib.util
from pubsub import pub
# 从YAML文件读取模块配置并动态加载模块
class ModuleLoader:
    def __init__(self, config_folder='config'):
     
        self.config_folder = config_folder
        self.modules = self.load_yaml_files()
# 扫描文件：查找所有 .yml 扩展名的配置文件
# 安全加载：使用 yaml.safe_load 防止YAML注入
# 过滤启用：只加载 enabled: true 的模块
# 异常处理：捕获YAML解析错误
    def load_yaml_files(self):
        """Load and parse YAML files from the config folder."""
        config_files = [os.path.join(self.config_folder, f) for f in os.listdir(self.config_folder) if f.endswith('.yml')]
        loaded_modules = []
        for file_path in config_files:
            with open(file_path, 'r') as stream:
                try:
                    config = yaml.safe_load(stream)
                    for module_name, module_config in config.items():
                        if module_config.get('enabled', False):
                            loaded_modules.append(module_config)
                except yaml.YAMLError as e:
                    print(f"Error loading {file_path}: {e}")
        return loaded_modules

    def load_modules(self):
        """Dynamically load and instantiate the modules based on the config."""
        instances = {}  # 存储实例的字典
        for module in self.modules:
            print(f"Enabling {module['path']}")
            # 解析模块路径
            module_path = module['path'].rsplit('.', 1)[0].replace('.', '/')  # e.g., "modules.servo"
            module_name = module['path'].split('.')[-1]  # 获取实例配置（支持单实例和多实例）
            instances_config = module.get('instances', [module.get('config')])  
            if instances_config[0] is None:
                instances_config = [{}]

            # 动态地导入模块
            spec = importlib.util.spec_from_file_location(module_name, f"{module_path}.py")
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)

            # 创建该模块的实例
            for instance_config in instances_config:
                # 将实例配置作为关键字参数（**kwargs）传递给模块的 __init__ 方法
                instance_name = module_name + '_' + instance_config.get('name') if instance_config.get('name') is not None else module_name # 使用模块名称和实例名称作为键，如果是单实例则使用 module_name

                instance = getattr(mod, module_name)(**instance_config)

                # 将实例存储在字典中

                instances[instance_name] = instance
                pub.sendMessage('log', msg=f"[ModuleLoader] Loaded module: {module_name} instance: {instance_name}")

        print("All modules loaded")
        return instances  # 返回实例字典
"""
模块加载器类
:param config_folder: 包含模块配置文件的文件夹
    配置文件示例:
    config/modules.yml


    蜂鸣器:
        enabled: true # 必需
        path: "modules.audio.buzzer.Buzzer" # 必需
        config: # 作为 **kwargs 传递给模块的 __init__ 方法
            pin: 27
            name: '蜂鸣器'
    
    示例:
    loader = ModuleLoader()
    modules = loader.load_modules()
    
    加载后引用模块:
    translator_inst = modules['翻译器']

 """
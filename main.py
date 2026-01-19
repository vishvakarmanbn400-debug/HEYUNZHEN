import os, sys
import logging
from time import sleep, time
import signal
# import schedule
from pubsub import pub
from modules.config import Config
from module_loader import ModuleLoader

# 日志系统配置 - 必须在创建LogWrapper之前配置
logging.basicConfig(filename=os.path.dirname(__file__) + '/app.log', level=logging.INFO, format='%(levelname)s: %(asctime)s %(message)s',
                            datefmt='%m/%d/%Y %I:%M:%S %p') 
from modules.logwrapper import LogWrapper

# 通过命令行参数决定运行模式
# manual 参数启用键盘控制模式，否则为正常模式
# 使用 Config.MODE_* 常量，确保类型安全
def mode():
    return Config.MODE_KEYBOARD if len(sys.argv) > 1 and sys.argv[1] == 'manual' else Config.MODE_LIVE

# ModuleLoader 扫描 config 文件夹下的YAML配置文件
# 根据配置创建对应的模块实例
# 返回模块实例字典，可通过模块名访问
def main():
    print('Starting...')
     # 获取当前文件所在目录作为项目根目录
    path = os.path.dirname(__file__)
    log = LogWrapper(path=os.path.dirname(__file__))

  # 信号处理：捕获SIGTERM信号，调用Config.exit安全退出
    signal.signal(signal.SIGTERM, Config.exit)
    
  # 动态加载模块
    loader = ModuleLoader(config_folder="config")
    module_instances = loader.load_modules()

# 根据需要使用 module_instances 在此处添加您的业务逻辑
# 示例：module_instances[0].some_method()
# vision = module_instances['vision']
## 输出所有模块实例键以供参考
# print(module_instances.keys())
# dict_keys(['ArduinoSerial', 'NeoPx', 'BrailleSpeak', 'Animate', 'Vision', 'PiTemperature', 'Servo_leg_l_hip', 'Servo_leg_l_knee', 'Servo_leg_l_ankle', 'Servo_leg_r_hip', 'Servo_leg_r_knee', 'Servo_leg_r_ankle', 'Servo_tilt', 'Servo_pan', 'Translator', 'Tracking_tracking', 'Sensor', 'Buzzer_buzzer'])
# 使用动画点头效果
# pub.sendMessage('animate', action='head_nod')
# sleep(1)
# pub.sendMessage('animate', action='head_shake')
# 在日志包装器中启用翻译器
# log.translator = module_instances['Translator'] # 为日志包装器设置翻译器
# 使用盲文语音功能说你好
# pub.sendMessage('speak', msg="Hi")
# 使用蜂鸣器播放生日快乐歌
# pub.sendMessage('play', song="happy birthday") # 也可使用：'merry christmas'
# 检查树莓派的温度
# pub.subscribe(self.handleTemp, 'temperature') # handleTemp 应接受 'value' 作为参数
# 移动树莓派舵机
# pub.sendMessage('piservo:move', angle=30)
# pub.sendMessage('piservo:move', angle=-30)
# 移动舵机
# pub.sendMessage('servo:<identifier>:mv', percentage=50) # 例如：servo:pan:mv
# pub.sendMessage('servo:<identifier>:mvabs', percentage=50) # 绝对位置。例如：servo:pan:mvabs
# 测试情感分析
# pub.sendMessage('speech', text='I am so happy today!')
# 测试语音输入
# pub.sendMessage('speech:listen')
# 启动循环或其他任务
    pub.sendMessage('log', msg="[Main] Loop started")
    second_loop = time()
    ten_second_loop = time()
    minute_loop = time()
    loop = True
    try:
        while loop:
            pub.sendMessage('loop')# 主循环，每次迭代都触发
            if time() - second_loop > 1:
                second_loop = time()
                pub.sendMessage('loop:1')# 每秒触发
            if time() - ten_second_loop > 10:
                ten_second_loop = time()
                pub.sendMessage('loop:10')# 每10秒触发
            if time() - minute_loop > 60:
                minute_loop = time()
                pub.sendMessage('loop:60')# 每分钟触发
                # schedule.run_pending()
# 异常处理机制
# exc_info=True 记录异常堆栈，便于调试
# 发送 exit 消息让所有模块执行清理操作
# finally 块确保资源释放
    except Exception as ex:
        logging.error(f"Exception: {ex}", exc_info=True)
        loop = False

    finally:
        pub.sendMessage("exit")
        pub.sendMessage("log", msg="[Main] loop ended")

if __name__ == '__main__':
    main()

import socket
import threading
import logging


class UDPChatClient:
    """UDP聊天室客户端类"""

    BUFFER_SIZE = 1024
    EXIT_COMMAND = 'EXIT'

    def __init__(self, server_host, server_port):
        """初始化聊天室客户端"""
        self.server_host = server_host
        self.server_port = server_port
        self.server_addr = (server_host, server_port)
        self.client_socket = None
        self.username = ""
        self.running = False

        # 配置日志
        logging.basicConfig(
            level=logging.INFO,
            format='%(message)s'
        )
        self.logger = logging.getLogger('UDPChatClient')

    def start(self):
        """启动客户端"""
        # 获取用户名
        self.username = input("请输入你的姓名: ").strip()
        while not self.username:
            self.logger.warning("用户名不能为空，请重新输入:")
            self.username = input().strip()

        try:
            # 创建UDP套接字
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.running = True

            self.logger.info(f'欢迎 {self.username} 来到聊天室---退出请输入 {self.EXIT_COMMAND}')

            # 启动接收消息线程
            recv_thread = threading.Thread(target=self._receive_messages, daemon=True)
            recv_thread.start()

            # 启动发送消息循环
            self._send_messages()

        except Exception as e:
            self.logger.error(f"客户端启动失败: {str(e)}")
        finally:
            self.stop()

    def _receive_messages(self):
        """接收服务器转发的消息"""
        while self.running:
            try:
                data = self.client_socket.recv(self.BUFFER_SIZE)
                if data:
                    message = data.decode('utf-8')
                    print(f"\n{message}")
                    print("请输入: ", end='', flush=True)
            except Exception as e:
                if self.running:  # 只有在运行状态下的错误才需要显示
                    self.logger.error(f"接收消息出错: {str(e)}")
                break

    def _send_messages(self):
        """发送消息到服务器"""
        while self.running:
            try:
                input_str = input("请输入: ").strip()
                if not input_str:
                    continue

                # 构建消息
                message = f"{self.username}:  {input_str}"

                # 发送消息到服务器
                self.client_socket.sendto(message.encode('utf-8'), self.server_addr)

                # 检查是否退出
                if input_str == self.EXIT_COMMAND:
                    self.running = False
                    break
            except Exception as e:
                self.logger.error(f"发送消息出错: {str(e)}")
                self.running = False
                break

    def stop(self):
        """停止客户端"""
        self.running = False
        if self.client_socket:
            self.client_socket.close()
        self.logger.info("已退出聊天室")


if __name__ == "__main__":
    # 服务器地址和端口（请根据实际情况修改）
    SERVER_HOST = '172.27.231.36'  # 服务器IP地址
    SERVER_PORT = 8888  # 服务器端口号

    # 创建并启动客户端
    client = UDPChatClient(SERVER_HOST, SERVER_PORT)
    try:
        client.start()
    except KeyboardInterrupt:
        client.running = False
        client.stop()

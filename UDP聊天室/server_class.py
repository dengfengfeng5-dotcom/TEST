import socket
import logging
from datetime import datetime


class UDPChatServer:
    """UDP聊天室服务器类"""

    # 服务器配置常量
    DEFAULT_HOST = ''  # 监听所有可用网络接口
    DEFAULT_PORT = 8888
    BUFFER_SIZE = 1024
    EXIT_COMMAND = 'EXIT'

    def __init__(self, host=DEFAULT_HOST, port=DEFAULT_PORT):
        """初始化聊天室服务器"""
        self.host = host
        self.port = port
        self.server_socket = None
        self.clients = {}  # 存储客户端地址与用户名的映射 {address: username}

        # 配置日志
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger('UDPChatServer')

    def start(self):
        """启动服务器"""
        try:
            # 创建UDP套接字
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            # 绑定地址和端口
            self.server_socket.bind((self.host, self.port))
            self.logger.info(f"服务器已启动，监听 {self.host}:{self.port}...")
            self.logger.info("聊天室已打开，等待客户端连接...")

            # 开始接收消息
            self._receive_messages()

        except Exception as e:
            self.logger.error(f"启动服务器失败: {str(e)}")
        finally:
            self.stop()

    def _receive_messages(self):
        """接收并处理客户端消息"""
        while True:
            try:
                # 接收客户端消息
                data, client_addr = self.server_socket.recvfrom(self.BUFFER_SIZE)
                message = data.decode('utf-8').strip()

                # 处理新客户端连接
                if client_addr not in self.clients:
                    self._handle_new_client(client_addr, message)
                    continue

                # 处理客户端退出
                if self.EXIT_COMMAND in message:
                    self._handle_client_exit(client_addr, message)
                    continue

                # 转发消息给其他客户端
                self._broadcast_message(client_addr, message)

            except Exception as e:
                self.logger.error(f"处理消息时出错: {str(e)}")

    def _handle_new_client(self, client_addr, username):
        """处理新客户端连接"""
        self.clients[client_addr] = username
        self.logger.info(f"新客户端连接: {username} ({client_addr[0]}:{client_addr[1]})")
        self.logger.info(f"当前在线人数: {len(self.clients)}")

        # 通知其他客户端有新用户加入
        join_msg = f"{username} 进入了聊天室"
        self._broadcast_system_message(join_msg, exclude_addr=client_addr)

    def _handle_client_exit(self, client_addr, message):
        """处理客户端退出"""
        username = self.clients.get(client_addr, "未知用户")
        # 从客户端列表移除
        if client_addr in self.clients:
            del self.clients[client_addr]

        self.logger.info(f"客户端离开: {username} ({client_addr[0]}:{client_addr[1]})")
        self.logger.info(f"当前在线人数: {len(self.clients)}")

        # 通知其他客户端用户离开
        exit_msg = f"{username} 离开了聊天室"
        self._broadcast_system_message(exit_msg)

    def _broadcast_message(self, sender_addr, message):
        """将消息广播给所有其他客户端"""
        sender_name = self.clients.get(sender_addr, "未知用户")
        self.logger.info(f"收到消息 from {sender_name}: {message}")

        # 发送给所有其他客户端
        for client_addr in self.clients:
            if client_addr != sender_addr:
                try:
                    self.server_socket.sendto(message.encode('utf-8'), client_addr)
                except Exception as e:
                    self.logger.error(f"发送消息给 {client_addr} 失败: {str(e)}")

    def _broadcast_system_message(self, message, exclude_addr=None):
        """广播系统消息"""
        encoded_msg = message.encode('utf-8')
        for client_addr in self.clients:
            if client_addr != exclude_addr:
                try:
                    self.server_socket.sendto(encoded_msg, client_addr)
                except Exception as e:
                    self.logger.error(f"发送系统消息给 {client_addr} 失败: {str(e)}")

    def stop(self):
        """停止服务器"""
        if self.server_socket:
            self.server_socket.close()
            self.logger.info("服务器已关闭")


if __name__ == '__main__':
    # 创建并启动服务器
    chat_server = UDPChatServer()
    try:
        chat_server.start()
    except KeyboardInterrupt:
        chat_server.logger.info("用户中断，服务器即将关闭")
        chat_server.stop()

import serial
import time
import struct
import sys

# 请根据您的实际情况配置串口号和波特率
# Windows 上通常为 'COM1', 'COM2' 等，根据您给出的截图是 'COM4'
PORT = 'COM4'  
BAUD = 38400

def send_cmd_and_wait(ser, cmd, expected_len, timeout=2):
    """发送命令并等待指定长度的响应"""
    print(f"-> 发送: {cmd.hex(' ').upper()}")
    ser.write(cmd)
    
    ser.timeout = timeout
    resp = ser.read(expected_len)
    
    if resp:
        print(f"<- 接收: {resp.hex(' ').upper()}")
    else:
        print("<- 接收: [超时未响应]")
        
    return resp

def capture_image():
    print(f"=== 尝试连接串口 {PORT} 波特率 {BAUD} ===")
    try:
        ser = serial.Serial(PORT, BAUD)
    except Exception as e:
        print(f"打开串口失败: {e}")
        print("请确认串口没有被SSCOM或其他软件占用，并安装了依赖：pip install pyserial")
        sys.exit(1)
        
    try:
        count = 1
        print("开始连续获取图片 (按 Ctrl+C 停止)...")
        while True:
            print(f"\n==================== 获取第 {count} 张图片 ====================")
            start_time = time.time()
            
            # 1. 停止当前帧刷新
            print("--- 1. 停止当前帧刷新 ---")
            cmd_stop = bytes.fromhex('56 00 36 01 00')
            send_cmd_and_wait(ser, cmd_stop, 5)
            
            # 2. 获取图片长度
            print("--- 2. 获取图片长度 ---")
            cmd_get_len = bytes.fromhex('56 00 34 01 00')
            resp_len = send_cmd_and_wait(ser, cmd_get_len, 9)
            
            if len(resp_len) != 9 or resp_len[:4] != bytes.fromhex('76 00 34 00'):
                print("获取长度失败或响应不正确，重试...")
                time.sleep(0.5)
                continue
                
            # 提取最后4个字节作为长度并解包 (大端模式)
            img_len_bytes = resp_len[5:9]
            img_len = struct.unpack('>I', img_len_bytes)[0]
            print(f"解析到图片长度: {img_len} bytes")
            
            if img_len == 0:
                print("错误: 图片长度为0，重试...")
                time.sleep(0.5)
                continue
                
            # 3. 获取图片
            print("--- 3. 获取图片数据 ---")
            # 根据协议: 0x56 + 序列号(00) + 0x32 + 0x0C + 0x00 + 操作方式(0A) + 起始地址(00000000) + 数据长度4B + 延时(00FF)
            cmd_get_img = bytes.fromhex('56 00 32 0C 00 0A 00 00 00 00') + img_len_bytes + bytes.fromhex('00 FF')
            print(f"-> 发送取图指令: {cmd_get_img.hex(' ').upper()}")
            ser.write(cmd_get_img)
            
            # 根据协议，摄像头首先回复 76 00 32 00 00 (5字节)
            reply1 = ser.read(5)
            
            ser.timeout = 10 # 给予足够的超时时间读取图片
            img_data = ser.read(img_len)
            
            # 读完数据后摄像头会再次回复 76 00 32 00 00
            reply2 = ser.read(5)
            
            # 检查图片特征 (FF D8 和 FF D9)
            if len(img_data) > 2 and img_data[:2] == b'\xff\xd8' and img_data[-2:] == b'\xff\xd9':
                print(f"-> 验证成功: 读取到完整JPEG (大小: {len(img_data)} bytes)")
            else:
                print("-> 警告: 没有检查到完整的 JPEG 头尾，图片可能损坏。")
            
            # 保存图片，加上序号避免覆盖
            import os
            filename = f"G:\\picture\\picture_{count:04d}.jpg"
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            with open(filename, 'wb') as f:
                f.write(img_data)
            print(f"=== 图片已成功保存至: {filename} ===")

            # 4. 恢复帧更新
            print("--- 4. 恢复帧更新 ---")
            cmd_resume = bytes.fromhex('56 00 36 01 02')
            send_cmd_and_wait(ser, cmd_resume, 5)

            end_time = time.time()
            print(f"第 {count} 张图片获取完毕，耗时 {end_time - start_time:.2f} 秒。")
            count += 1
            
    except KeyboardInterrupt:
        print("\n\n用户已中止连续拍照 (Ctrl+C)。")
    except Exception as e:
        print(f"\n发生错误: {e}")
    finally:
        ser.close()
        print("串口已关闭。")

if __name__ == "__main__":
    capture_image()
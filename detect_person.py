import cv2
import os
import glob
import sys

def detect_people():
    try:
        from ultralytics import YOLO
    except ImportError:
        print("为了达到更高的识别精度，我们需要引入轻量级的深度学习库 `ultralytics`。")
        print("请您先在终端中运行以下命令进行安装：\npip install ultralytics")
        sys.exit(1)

    folder_path = "G:\\picture"
    # 获取文件夹下所有的 jpg 图片
    image_files = glob.glob(os.path.join(folder_path, "*.jpg"))

    if not image_files:
        print(f"目录 {folder_path} 中没有找到图片。请先拍摄一些图片。")
        return

    # 初始化最新的轻量级目标检测模型 YOLOv8 nano版
    # 相比传统的HOG，YOLO 这种纯神经网络不仅准，而且现在的 MCU（如K210, ESP32-S3）都已经内置了神经网络加速器，都是跑这类缩小版模型（TinyML）
    print("正在加载轻量级AI视觉模型，首次启动会自动下载(约6MB)，请稍候...")
    model = YOLO("yolov8n.pt")

    print(f"共找到 {len(image_files)} 张图片，开始高精度检测...")

    for img_path in image_files:
        filename = os.path.basename(img_path)
        img = cv2.imread(img_path)
        
        if img is None:
            continue
            
        # 我们使用模型进行【追踪】 (Tracking)，设定置信度 conf=0.3，只提取人类。
        # persist=True 表示把这些离散的图片当成连续的帧，从而给同一个人分配固定的 ID
        results = model.track(source=img, conf=0.3, classes=[0], persist=True, verbose=False)
        
        result = results[0]
        boxes = result.boxes
        
        # 结果绘制在图片上，此时不仅会画框和打印 person，还会加上 id，比如 person 1, person 2
        annotated_img = result.plot()
        
        if len(boxes) > 0:
            # 提取每个人分配到的编号 (ID)
            track_ids = boxes.id.int().cpu().tolist() if boxes.id is not None else []
            print(f"[发现目标!] {filename}: 高精度检测到 {len(boxes)} 个人, 身份编号(IDs): {track_ids}")
        else:
            print(f"[ 安全 ] {filename}: 未检测到人")

        # 弹窗显示结果，统一缩放到一定尺寸方便观看
        height, width = annotated_img.shape[:2]
        if width > 800:
            scale = 800 / width
            annotated_img = cv2.resize(annotated_img, (800, int(height * scale)))
            
        cv2.imshow("Advanced Person Detection", annotated_img)
        
        # 停顿并等待按键：按 'q' 键退出，按其他任意键查看下一张
        print(" -> 请在图片窗口按下任意按键查看下一张 (按 'q' 退出)...")
        key = cv2.waitKey(0) & 0xFF
        if key == ord('q'):
            break

    cv2.destroyAllWindows()
    print("检测结束。")

if __name__ == "__main__":
    detect_people()

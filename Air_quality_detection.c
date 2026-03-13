#include <stdint.h>
#include <stdio.h>

void parse_sensor_data(const uint8_t *data) {
    // 检查起始位
    if (data[0] != 0xFE) {
        printf("错误：起始位不匹配，期望0xFE，收到0x%02X\n", data[0]);
        return;
    }

    // 解析各数据字段
    uint16_t tvoc = (uint16_t)((data[1] << 8) | data[2]);
    uint16_t hcho = (uint16_t)((data[3] << 8) | data[4]);
    uint16_t aqi = (uint16_t)((data[5] << 8) | data[6]);
    uint16_t co2 = (uint16_t)((data[7] << 8) | data[8]);
    uint16_t preheat_time = (uint16_t)((data[13] << 8) | data[14]);
    uint8_t check = data[15];

    // 打印结果
    printf("TVOC(ppb): %u 【range:1-10000】\n", tvoc);
    printf("jiaquan(ppb): %u 【range:1-2000】\n", hcho);
    printf("TVOC--AQI data: %u 【range:1-500】\n", aqi);
    printf("CO2: %u 【range:0-5000】\n", co2);
    printf("last time: %us 【200s】\n", preheat_time);
    printf("check data: 0x%02X\n", check);
}

int main() {
    // 测试数据示例：模拟16字节传感器数据
    uint8_t test_data[16] = {
        // 0xFE,       // Byte0: 起始位
        // 0x00, 0x01, // Byte1-2: TVOC=1ppb
        // 0x00, 0x01, // Byte3-4: 甲醛=1ppb
        // 0x00, 0x00, // Byte5-6: AQI=0
        // 0x00, 0x01, // Byte7-8: CO2=1
        // 0x00, 0x00, // Byte9-10: 预留
        // 0x00, 0x00, // Byte11-12: 预留
        // 0x00, 0xC8, // Byte13-14: 预热时间=200秒 (0x00C8 = 200)
        // 0x00        // Byte15: 校验
        0xFE, 0x00, 0x2A, 0x00, 0x08, 0x00, 0x0F, 0x01, 0xB5, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0xF5
    };

    // 调用解析函数
    parse_sensor_data(test_data);

    return 0;
}
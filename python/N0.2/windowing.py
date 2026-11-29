"""N0.2 实验二：频谱泄漏与窗函数（矩形窗 vs 汉宁窗）

验收：能解释"非整数周期截断 -> 泄漏"，
      并能说出矩形窗与汉宁窗在主瓣宽度 / 旁瓣高度上的取舍。

图存档：assets/figures/W02-leakage-window.png
"""

import numpy as np
import matplotlib.pyplot as plt


def main():
    # TODO 1：构造单频信号，但让截断长度不是整周期
    #   建议：fs = 1000 Hz，f = 50.5 Hz（而不是 50 Hz），N = 1000
    fs = 1000 #采样率
    N = 1000 #采样点数
    x = np.arange(N) / fs #每个点间隔0.001s,采样率1000Hz
    y_50_5 = np.sin(2 * np.pi * 50.5 * x)

    y_50 = np.sin(2 * np.pi * 50 * x)   ##整周期信号

    # TODO 2：分别加矩形窗（不加窗）和汉宁窗 np.hanning(N)
    window_y_50_5 = y_50_5 * np.hanning(N)  ##汉宁窗
    no_window_y_50_5 = y_50_5     #矩形窗（不加窗）

    window_y_50 = y_50 * np.hanning(N)  ##整周期信号汉宁窗
    no_window_y_50 = y_50     #整周期信号矩形窗（不加窗）
    # TODO 3：做 FFT，画两条幅度谱（dB 更好看旁瓣）
    F_window_y_50_5 = np.fft.fft(window_y_50_5)

    F_window_y_50_5 = F_window_y_50_5 / N  #归一化

    F_no_window_y_50_5 = np.fft.fft(no_window_y_50_5)

    F_no_window_y_50_5 = F_no_window_y_50_5 / N  #归一化
    # TODO 4：对照实验
    #   - f = 50 Hz（整周期）时泄漏几乎消失
    #   - 改 N 观察主瓣宽度变化，验证主瓣宽度 ~ fs/N
    F_window_y_50 = np.fft.fft(window_y_50)  #完整加窗周期信号fft
    F_window_y_50 = F_window_y_50 / N    #完整加窗周期信号归一化

    F_no_window_y_50 = np.fft.fft(no_window_y_50)     #完整周期信号fft
    F_no_window_y_50 = F_no_window_y_50 / N  #完整周期信号归一化
    

    #频率轴
    freqs = fs/N * np.arange(N)  #频率轴

    
    # TODO 5：保存图到 assets/figures/W02-leakage-window.png
    plt.figure(figsize=(10, 4))
    plt.subplot(2, 1, 1)
    plt.plot(freqs, 20 * np.log10(np.abs(F_window_y_50_5[:N])))
    plt.subplot(2, 1, 1)
    plt.plot(freqs, 20 * np.log10(np.abs(F_no_window_y_50_5[:N])))
    plt.subplot(2, 1, 2)
    plt.title('Leakage and Windowing')
    plt.xlabel('Frequency [Hz]')
    plt.ylabel('Amplitude [dB]')
    plt.legend(['No Window', 'Hanning Window', 'No Window (50.5Hz)', 'Hanning Window (50.5Hz)'])
    plt.plot(freqs, 20 * np.log10(np.abs(F_window_y_50)))
    plt.subplot(2, 1, 2)
    plt.plot(freqs, 20 * np.log10(np.abs(F_no_window_y_50)))
    plt.title('Leakage and Windowing')
    plt.xlabel('Frequency [Hz]')
    plt.ylabel('Amplitude [dB]')
    plt.legend(['Hanning Window (50Hz)', 'No Window (50Hz)'])
    plt.grid()
    plt.savefig('assets/figures/W02-leakage-window.png')
    plt.show()

    pass


if __name__ == "__main__":
    main()

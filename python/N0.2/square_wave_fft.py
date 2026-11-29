"""N0.2 实验一：方波谐波分析（FFT）

验收：能说清频谱分辨率 Δf = fs/N 与采样率/点数的关系；
      图上能看到奇次谐波，幅度按 1/n 衰减。

图存档：assets/figures/W02-square-harmonics.png
"""

import numpy as np
import matplotlib.pyplot as plt


fs = 1000 #采样率
f0 = 5 #方波频率
N = 1000 #采样点数
t = np.arange(N) / fs
print(t)
##生成方波
sin_f = np.sin(2 * np.pi * f0 * t)
square_wave = np.where(np.sign(sin_f) >= 0, 1, -1)

##做 FFT
F_square = np.fft.fft(square_wave) ##做FFT
F_square = F_square / N ##归一化

#频率轴
freqs = fs/N * np.arange(N//2 + 1)  #频率轴


##画图
plt.figure(figsize=(10, 4))
plt.subplot(2, 1, 1)
plt.plot(t, square_wave)
plt.subplot(2, 1, 2)
#F_square是复数数组，plot遇到复数数组报错，使用abs()取幅度 //2是因为我们现在生成的频率轴只有一半
plt.plot(freqs, np.abs(F_square)[:N//2 + 1])  
plt.title('Square Wave')
plt.xlabel('Frequency [Hz]')
plt.ylabel('Amplitude')
plt.legend()
plt.grid()
plt.tight_layout()
plt.savefig('assets/figures/W02-square-harmonics.png')
plt.show()















def main():
    # TODO 1：生成方波
    #   建议 f0 = 5 Hz、fs = 1000 Hz、N = 1000（先自己算一遍 Δf）
    #   方波可以用 np.sign(np.sin(2*np.pi*f0*t))
    #fs = 1000 #采样率
    #f0 = 5 #方波频率
    #N = 1000 #采样点数
    #t = np.arange(N) / fs
    #print(t)
    # TODO 2：做 FFT
    #   - 取幅度谱 |X[k]| / N（或 *2/N，注意直流和奈奎斯特 bins）
    #   - 频率轴 f = k * fs / N，只画 0 ~ fs/2

    # TODO 3：标注理论值
    #   奇次谐波幅度 ∝ 1/n；用理论值画散点/竖线与实测谱峰对照

    # TODO 4：改 N 和 fs 各做一次对照，验证 Δf = fs/N
    #   例如 (fs=1000, N=1000) vs (fs=1000, N=200) vs (fs=2000, N=1000)

    # TODO 5：保存图到 assets/figures/W02-square-harmonics.png
    pass


#if __name__ == "__main__":
    main()

import numpy as np
import matplotlib.pyplot as plt

fs_8 = 8 ##采样频率

f_5 = 5

t_8 = np.arange(10)/fs_8
t_fine = np.linspace(0,t_8[-1],2000)
t_false = np.linspace(0,t_8[-1],2000)

print(t_8)
y =  np.cos(2*np.pi*f_5*t_8) 
y_fine = np.cos(2*np.pi*f_5*t_fine) 
y_false = np.cos(2*np.pi*3*t_false) 
print(y)
print(y_fine)
print(y_false)


plt.figure(figsize=(10,6))
plt.plot(t_8,y, 'o-',label='5Hz Cosine Wave Sampled at 8Hz') 
plt.plot(t_fine, y_fine, '-',label='5Hz Cosine Wave')  
plt.plot(t_false, y_false, '-',label='3Hz Cosine Wave')  
plt.legend()
plt.title('Sampling Frequency: 8')
plt.xlabel('Time [s]')
plt.ylabel('Amplitude')
plt.grid()
plt.tight_layout()
plt.show()

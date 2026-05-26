import os
import numpy as np
import librosa
from scipy.io import wavfile
from scipy.fft import fft, ifft
from scipy.signal import stft
import pickle
import joblib
import soundfile as sf

def compute_mfcc(signal, sample_rate, n_mfcc=50):
    # 确保信号是 float32 且在 [-1, 1] 之间
    if signal.dtype != np.float32:
        signal = signal.astype(np.float32)
    if np.max(np.abs(signal)) > 1.0:
        signal = signal / np.max(np.abs(signal))
    
    pre_emphasis = 0.97
    emphasized_signal = np.append(signal[0], signal[1:] - pre_emphasis * signal[:-1])
    
    frame_size = 0.025
    frame_stride = 0.01
    frame_length, frame_step = frame_size * sample_rate, frame_stride * sample_rate
    signal_length = len(emphasized_signal)
    frame_length = int(round(frame_length))
    frame_step = int(round(frame_step))
    num_frames = int(np.ceil(float(np.abs(signal_length - frame_length)) / frame_step))
    
    pad_signal_length = num_frames * frame_step + frame_length
    z = np.zeros((pad_signal_length - signal_length))
    pad_signal = np.append(emphasized_signal, z)
    
    indices = np.tile(np.arange(0, frame_length), (num_frames, 1)) + np.tile(np.arange(0, num_frames * frame_step, frame_step), (frame_length, 1)).T
    frames = pad_signal[indices.astype(np.int32, copy=False)]
    
    frames *= np.hamming(frame_length)
    
    NFFT = 512
    mag_frames = np.absolute(fft(frames, NFFT))
    pow_frames = ((1.0 / NFFT) * ((mag_frames) ** 2))
    pow_frames = pow_frames[:, :int(NFFT/2) + 1]
    
    low_freq_mel = 0
    high_freq_mel = (2595 * np.log10(1 + (sample_rate / 2) / 700))
    nfilt = n_mfcc + 1
    mel_points = np.linspace(low_freq_mel, high_freq_mel, nfilt + 2)
    hz_points = (700 * (10**(mel_points / 2595) - 1))
    bin = np.floor((NFFT + 1) * hz_points / sample_rate)
    
    fbank = np.zeros((nfilt, int(np.floor(NFFT / 2 + 1))))
    for m in range(1, nfilt + 1):
        f_m_minus = int(bin[m - 1])
        f_m = int(bin[m])
        f_m_plus = int(bin[m + 1])
        
        for k in range(f_m_minus, f_m):
            fbank[m - 1, k] = (k - bin[m - 1]) / (bin[m] - bin[m - 1])
        for k in range(f_m, f_m_plus):
            fbank[m - 1, k] = (bin[m + 1] - k) / (bin[m + 1] - bin[m])
    
    filter_banks = np.dot(pow_frames, fbank.T)
    filter_banks = np.where(filter_banks == 0, np.finfo(float).eps, filter_banks)
    filter_banks = 20 * np.log10(filter_banks)
    
    cep_lifter = 22
    num_ceps = n_mfcc
    (nframes, ncoeff) = filter_banks.shape
    n = np.arange(ncoeff)
    lift = 1 + (cep_lifter / 2) * np.sin(np.pi * n / cep_lifter)
    mfcc = dct(filter_banks, type=2, axis=1, norm='ortho')[:, 1 : (num_ceps + 1)]
    mfcc *= lift[1:(num_ceps + 1)]
    
    return mfcc

def dct(x, type=2, axis=-1, norm=None):
    x = np.asarray(x)
    if type == 2:
        n = x.shape[axis]
        k = np.arange(n)
        w = np.exp(-1j * np.pi * k / (2 * n))
        result = np.fft.fft(x * w, axis=axis)
        result = np.real(result) * 2
        if norm == 'ortho':
            result[..., 0] /= np.sqrt(n)
            result[..., 1:] /= np.sqrt(n / 2)
        return result
    return x

def compute_spectral_centroid(signal, sample_rate):
    try:
        freqs, times, Zxx = stft(signal, fs=sample_rate, nperseg=512)
        magnitude = np.abs(Zxx)
        freqs_2d = np.tile(freqs, (magnitude.shape[1], 1)).T
        mag_sum = np.sum(magnitude, axis=0)
        # 避免除零
        mag_sum = np.where(mag_sum == 0, 1e-10, mag_sum)
        spectral_centroid = np.sum(freqs_2d * magnitude, axis=0) / mag_sum
        spectral_centroid = np.nan_to_num(spectral_centroid)
        return np.mean(spectral_centroid), np.std(spectral_centroid), np.max(spectral_centroid)
    except:
        return 0.0, 0.0, 0.0

def compute_zero_crossing_rate(signal):
    zero_crossings = np.where(np.diff(np.sign(signal)))[0]
    return len(zero_crossings) / len(signal)

def compute_spectral_flatness(signal, sample_rate):
    try:
        freqs, times, Zxx = stft(signal, fs=sample_rate, nperseg=512)
        magnitude = np.abs(Zxx) + 1e-10
        # 避免 log(0)
        magnitude = np.where(magnitude <= 0, 1e-10, magnitude)
        geometric_mean = np.exp(np.mean(np.log(magnitude), axis=0))
        arithmetic_mean = np.mean(magnitude, axis=0) + 1e-10
        flatness = geometric_mean / arithmetic_mean
        return np.mean(flatness)
    except:
        return 0.0

def compute_chroma(signal, sample_rate):
    freqs, times, Zxx = stft(signal, fs=sample_rate, nperseg=512)
    magnitude = np.abs(Zxx)
    chroma_bins = 12
    freq_bins = np.linspace(0, sample_rate/2, magnitude.shape[0])
    chroma = np.zeros((chroma_bins, magnitude.shape[1]))
    
    for i in range(chroma_bins):
        center_freq = 440 * 2 ** (i / 12)
        freq_range = [center_freq * 2**(-1/24), center_freq * 2**(1/24)]
        mask = (freq_bins >= freq_range[0]) & (freq_bins <= freq_range[1])
        if np.any(mask):
            chroma[i] = np.sum(magnitude[mask], axis=0)
    
    chroma = chroma / np.max(chroma) if np.max(chroma) > 0 else chroma
    return np.mean(chroma, axis=1)

def compute_mel_spectrogram(signal, sample_rate):
    freqs, times, Zxx = stft(signal, fs=sample_rate, nperseg=512)
    magnitude = np.abs(Zxx)
    mel_bins = 128
    low_freq_mel = 0
    high_freq_mel = 2595 * np.log10(1 + (sample_rate / 2) / 700)
    mel_points = np.linspace(low_freq_mel, high_freq_mel, mel_bins + 2)
    hz_points = 700 * (10**(mel_points / 2595) - 1)
    
    mel_filter = np.zeros((mel_bins, len(freqs)))
    for m in range(1, mel_bins + 1):
        f_m_minus = np.argmin(np.abs(freqs - hz_points[m-1]))
        f_m = np.argmin(np.abs(freqs - hz_points[m]))
        f_m_plus = np.argmin(np.abs(freqs - hz_points[m+1]))
        
        for k in range(f_m_minus, f_m):
            mel_filter[m - 1, k] = (freqs[k] - hz_points[m-1]) / (hz_points[m] - hz_points[m-1])
        for k in range(f_m, f_m_plus):
            mel_filter[m - 1, k] = (hz_points[m+1] - freqs[k]) / (hz_points[m+1] - hz_points[m])
    
    mel_spec = np.dot(mel_filter, magnitude)
    return np.mean(mel_spec, axis=1)

def features(X, sample_rate):
    X = X.astype(np.float32)
    
    # 确保输入有效
    if len(X) == 0 or np.all(X == 0):
        # 返回零特征向量
        return np.zeros(219)
    
    flatness = compute_spectral_flatness(X, sample_rate)
    zerocr = compute_zero_crossing_rate(X)
    
    freqs, times, Zxx = stft(X, fs=sample_rate, nperseg=512)
    S = np.abs(Zxx)
    
    # 安全计算
    S_safe = np.where(S == 0, 1e-10, S)
    meanMagnitude = np.mean(S)
    stdMagnitude = np.std(S)
    maxMagnitude = np.max(S)
    
    meancent, stdcent, maxcent = compute_spectral_centroid(X, sample_rate)
    
    mfccs = compute_mfcc(X, sample_rate, n_mfcc=50)
    mfccs_mean = np.mean(mfccs, axis=0)
    mfccs_std = np.std(mfccs, axis=0)
    mfccs_max = np.max(mfccs, axis=0)
    
    chroma = compute_chroma(X, sample_rate)
    mel = compute_mel_spectrogram(X, sample_rate)
    
    contrast = np.zeros(7)
    for i in range(7):
        freq_range = [200 * (2**i), 200 * (2**(i+1))]
        mask = (freqs >= freq_range[0]) & (freqs <= freq_range[1])
        if np.any(mask):
            contrast[i] = np.mean(S[mask]) if np.any(S[mask] > 0) else 0
    
    pitchmean = 0
    pitchmax = 0
    pitchstd = 0
    pitch_tuning_offset = 0
    
    rmse = np.sqrt(np.mean(X**2))
    meanrms = rmse
    maxrms = np.max(np.abs(X))
    stdrms = np.std(X)
    
    ext_features = np.array([
        flatness, zerocr, meanMagnitude, maxMagnitude, meancent, stdcent,
        maxcent, stdMagnitude, pitchmean, pitchmax, pitchstd,
        pitch_tuning_offset, meanrms, maxrms, stdrms
    ])
    
    ext_features = np.concatenate((ext_features, mfccs_mean, mfccs_std, mfccs_max, chroma, mel, contrast))
    
    # 确保没有 NaN 或 Inf
    ext_features = np.nan_to_num(ext_features, nan=0.0, posinf=0.0, neginf=0.0)
    
    return ext_features

def compute_volume(data):
    """计算音频音量 RMS (Root Mean Square)"""
    if len(data) == 0:
        return 0.0
    rms = np.sqrt(np.mean(data ** 2))
    return float(rms)

def extract_features(file_path, pad=False):
    try:
        print(f"[DEBUG] 开始提取特征: {file_path}")
        if not os.path.exists(file_path):
            print(f"[ERROR] 文件不存在: {file_path}")
            return None, 0.0
        
        data = None
        sample_rate = None
        
        # 方法1: 首先尝试用 soundfile - 它支持最多的格式包括 webm/opus
        try:
            print("[DEBUG] 尝试使用 soundfile 加载音频")
            data, sample_rate = sf.read(file_path, dtype='float32')
            print(f"[DEBUG] soundfile 加载成功: {len(data)} 样本, 采样率: {sample_rate}")
        except Exception as e1:
            print(f"[DEBUG] soundfile 加载失败: {e1}")
            
            # 方法2: 尝试 scipy.wavfile - 标准 wav 格式
            try:
                print("[DEBUG] 尝试使用 scipy.wavfile 加载")
                sample_rate, data = wavfile.read(file_path)
                if len(data.shape) > 1:
                    data = np.mean(data, axis=1)
                data = data.astype(np.float32)
                print(f"[DEBUG] scipy.wavfile 加载成功: {len(data)} 样本, 采样率: {sample_rate}")
            except Exception as e2:
                print(f"[DEBUG] scipy.wavfile 加载失败: {e2}")
                
                # 方法3: 尝试 librosa
                try:
                    print("[DEBUG] 尝试使用 librosa 加载")
                    data, sample_rate = librosa.load(file_path, sr=None, duration=30)  # 限制30秒避免卡住
                    print(f"[DEBUG] librosa 加载成功: {len(data)} 样本, 采样率: {sample_rate}")
                except Exception as e3:
                    print(f"[ERROR] 所有加载方法都失败: {e3}")
                    import traceback
                    traceback.print_exc()
                    return None, 0.0
        
        # 确保数据是一维的
        if len(data.shape) > 1:
            data = np.mean(data, axis=1)
            print(f"[DEBUG] 转换为单声道: {len(data)} 样本")
        
        # 计算音量（在归一化前）
        volume = compute_volume(data)
        print(f"[DEBUG] 原始音量 (RMS): {volume:.6f}")
        
        # 归一化到 [-1, 1]
        max_val = np.max(np.abs(data))
        if max_val > 0:
            data = data / max_val
            print(f"[DEBUG] 音频已归一化")
        else:
            print("[ERROR] 音频数据全为0")
            return None, 0.0
        
        if pad:
            target_len = int(sample_rate * 3)
            if len(data) < target_len:
                data = np.pad(data, (0, target_len - len(data)))
            elif len(data) > target_len:
                data = data[:target_len]
        
        print(f"[DEBUG] 开始计算特征向量...")
        feat = features(data, sample_rate)
        print(f"[DEBUG] 特征向量计算完成, 维度: {feat.shape if hasattr(feat, 'shape') else 'N/A'}")
        return feat, volume
    except Exception as e:
        print(f"[ERROR] extract_features 发生异常: {str(e)}")
        import traceback
        traceback.print_exc()
        return None, 0.0

FEATURES_PATH = 'features/6-category/librosa_casia/'

def get_data(config, file_path, train=True):
    features_data = extract_features(file_path)
    if features_data is None:
        return None
    
    scaler_path = os.path.join(config.checkpoint_path, 'SCALER_LIBROSA.m')
    if os.path.exists(scaler_path):
        scaler = joblib.load(scaler_path)
        features_data = scaler.transform(features_data.reshape(1, -1))[0]
    
    output_path = os.path.join(FEATURES_PATH, 'test.p' if not train else 'train.p')
    os.makedirs(FEATURES_PATH, exist_ok=True)
    
    if os.path.exists(output_path):
        try:
            existing = pickle.load(open(output_path, 'rb'))
        except:
            existing = {'X': [], 'y': []}
    else:
        existing = {'X': [], 'y': []}
    
    existing['X'].append(features_data)
    existing['y'].append(0)
    
    pickle.dump(existing, open(output_path, 'wb'))
    return features_data

def load_feature(config, train=True):
    file_path = os.path.join(FEATURES_PATH, 'test.p' if not train else 'train.p')
    if os.path.exists(file_path):
        data = pickle.load(open(file_path, 'rb'))
        if data['X']:
            return np.array([data['X'][-1]])
    return None

def extract_and_normalize(file_path, checkpoint_path):
    """直接提取并归一化特征，不使用文件缓存"""
    features_data, volume = extract_features(file_path)
    if features_data is None:
        return None, volume
    
    scaler_path = os.path.join(checkpoint_path, 'SCALER_LIBROSA.m')
    if os.path.exists(scaler_path):
        scaler = joblib.load(scaler_path)
        features_data = scaler.transform(features_data.reshape(1, -1))[0]
    
    return np.array([features_data]), volume
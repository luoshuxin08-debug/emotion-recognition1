// 全局变量
const API_URL = '/api';
let currentFile = null;
let selectedModel = 'cnn1d_librosa';
let accessToken = localStorage.getItem('accessToken');
let currentUsername = localStorage.getItem('username');

// 录音相关变量
let mediaRecorder = null;
let audioChunks = [];
let audioContext = null;
let analyser = null;
let animationId = null;
let liveResultChart = null; // 随心言专用图表
let currentAudioBlob = null; // 当前录音的Blob
let currentAudioFile = null; // 当前录音的File对象
let currentAudioUrl = null; // 当前录音的URL
let cachedAnalysisHistory = [];
let cachedDailyMoodHistory = [];
let activeHistoryTab = 'analysis';
let activeTrendPeriod = 'week';
let trendLineChart = null;
let trendBarChart = null;

// DOM 元素
const elements = {
    // 上传相关
    uploadArea: document.getElementById('uploadArea'),
    fileInput: document.getElementById('fileInput'),
    uploadBtn: document.getElementById('uploadBtn'),
    fileInfo: document.getElementById('fileInfo'),
    fileName: document.getElementById('fileName'),
    fileSize: document.getElementById('fileSize'),
    removeBtn: document.getElementById('removeBtn'),
    
    // 模型选择
    modelList: document.getElementById('modelList'),
    
    // 分析按钮
    analyzeBtn: document.getElementById('analyzeBtn'),
    btnText: document.querySelector('.btn-text'),
    btnLoader: document.querySelector('.btn-loader'),
    
    // 结果展示
    resultsSection: document.getElementById('resultsSection'),
    emotionIcon: document.getElementById('emotionIcon'),
    emotionName: document.getElementById('emotionName'),
    emotionConfidence: document.getElementById('emotionConfidence'),
    resultType: document.getElementById('resultType'),
    probabilityChart: document.getElementById('probabilityChart'),
    radarChart: document.getElementById('radarChart'),
    infoList: document.getElementById('infoList'),
    
    // 历史记录
    historyList: document.getElementById('historyList'),
    historySection: document.getElementById('historySection'),
    
    // 用户认证
    guestMode: document.getElementById('guestMode'),
    loggedIn: document.getElementById('loggedIn'),
    username: document.getElementById('username'),
    loginBtn: document.getElementById('loginBtn'),
    
    // 模态框
    loginModal: document.getElementById('loginModal'),
    closeLoginModal: document.getElementById('closeLoginModal'),
    modalTitle: document.getElementById('modalTitle'),
    authForm: document.getElementById('authForm'),
    authUsername: document.getElementById('authUsername'),
    authPassword: document.getElementById('authPassword'),
    authEmail: document.getElementById('authEmail'),
    emailLabel: document.getElementById('emailLabel'),
    submitBtn: document.getElementById('submitBtn'),
    authSwitch: document.getElementById('authSwitch'),
    registerLink: document.getElementById('registerLink'),
    
    // 个人中心
    profileModal: document.getElementById('profileModal'),
    closeProfileModal: document.getElementById('closeProfileModal'),
    profileUsername: document.getElementById('profileUsername'),
    analysisCount: document.getElementById('analysisCount'),
    profileLogoutBtn: document.getElementById('profileLogoutBtn'),
    profileAvatar: document.getElementById('profileAvatar'),
    avatarPlaceholder: document.getElementById('avatarPlaceholder'),
    avatarContainer: document.getElementById('avatarContainer'),
    avatarInput: document.getElementById('avatarInput'),
    changeUsernameForm: document.getElementById('changeUsernameForm'),
    newUsername: document.getElementById('newUsername'),
    changePasswordForm: document.getElementById('changePasswordForm'),
    newPassword: document.getElementById('newPassword'),
    
    // 历史记录模态框
    historyModal: document.getElementById('historyModal'),
    closeHistoryModal: document.getElementById('closeHistoryModal'),
    historyContent: document.getElementById('historyContent'),
    historyCount: document.getElementById('historyCount'),
    
    // 下拉菜单
    userInfo: document.getElementById('userInfo'),
    userDropdown: document.getElementById('userDropdown'),
    profileBtn: document.getElementById('profileBtn'),
    historyBtn: document.getElementById('historyBtn'),
    logoutBtn: document.getElementById('logoutBtn'),
    userIcon: document.querySelector('.user-info .user-icon'),
    
    // 随心言 (Live Recording)
    liveModal: document.getElementById('liveModal'),
    openLiveModalBtn: document.getElementById('openLiveModalBtn'),
    closeLiveModal: document.getElementById('closeLiveModal'),
    recordBtn: document.getElementById('recordBtn'),
    stopBtn: document.getElementById('stopBtn'),
    cancelBtn: document.getElementById('cancelBtn'),
    liveStatus: document.getElementById('liveStatus'),
    liveActions: document.getElementById('liveActions'),
    recordHint: document.getElementById('recordHint'),
    visualizer: document.getElementById('visualizer'),
    
    // 随心言分析结果
    liveResultPanel: document.getElementById('liveResultPanel'),
    liveEmptyState: document.getElementById('liveEmptyState'),
    liveResultContent: document.getElementById('liveResultContent'),
    liveEmotionIcon: document.getElementById('liveEmotionIcon'),
    liveEmotionText: document.getElementById('liveEmotionText'),
    liveConfidenceBar: document.getElementById('liveConfidenceBar'),
    liveConfidenceText: document.getElementById('liveConfidenceText'),
    liveResultChart: document.getElementById('liveResultChart'),
    setDailyMoodBtn: document.getElementById('setDailyMoodBtn'),
    
    // 每日心情
    dailyMood: document.getElementById('dailyMood'),
    moodIcon: document.getElementById('moodIcon'),
    moodText: document.getElementById('moodText'),
    openTrendModalBtn: document.getElementById('openTrendModalBtn'),
    trendModal: document.getElementById('trendModal'),
    closeTrendModal: document.getElementById('closeTrendModal'),
    trendSummary: document.getElementById('trendSummary'),
    trendLineChart: document.getElementById('trendLineChart'),
    trendBarChart: document.getElementById('trendBarChart'),
    
    // 加载遮罩和提示
    loadingOverlay: document.getElementById('loadingOverlay'),
    toast: document.getElementById('toast')
};

// 情感图标映射
const emotionIcons = {
    'angry': '😠',
    'disgust': '🤢',
    'fear': '😨',
    'happy': '😊',
    'neutral': '😐',
    'sad': '😢',
    'surprise': '😲'
};

// 情感中文名映射
const emotionChinese = {
    'angry': '愤怒',
    'disgust': '厌恶',
    'fear': '恐惧',
    'happy': '快乐',
    'neutral': '平静',
    'sad': '悲伤',
    'surprise': '惊讶'
};

// 情感颜色映射
const emotionColors = {
    'angry': '#e74c3c',
    'disgust': '#27ae60',
    'fear': '#9b59b6',
    'happy': '#f39c12',
    'neutral': '#95a5a6',
    'sad': '#3498db',
    'surprise': '#e91e63'
};

// 情感语录映射
const emotionQuotes = {
    'angry': [
        '✨ 深呼吸，让自己平静下来。喝杯水，散散步。',
        '🌿 愤怒是拿别人的错误惩罚自己，不值得的。',
        '💫 试着微笑，心情会慢慢好起来的。',
        '🌈 你无法改变已发生的事，但可以改变对待它的方式。'
    ],
    'disgust': [
        '🌸 接受不完美，这也是生活的一部分。',
        '🌻 换个角度看问题，也许会有不一样的发现。',
        '🌺 保持内心平静，不要被外界事物影响心情。',
        '💮 每个人都有自己的喜好，尊重差异是一种智慧。'
    ],
    'fear': [
        '💪 别害怕，你不是一个人在战斗！',
        '🛡️ 恐惧是纸老虎，直视它就会消失。',
        '✨ 克服恐惧，是成长的机会，相信自己，你可以的！',
        '🌟 深呼吸，你比你想象的更强大，勇敢迈出第一步！'
    ],
    'happy': [
        '🎉 太棒了！看到你快乐真好！',
        '🎊 快乐是会传染的，分享给身边的人吧！',
        '✨ 珍惜当下，快乐值得被好好感受！',
        '🌟 今天的你闪闪发光，保持这份好心情！'
    ],
    'neutral': [
        '☕ 平静是很好的状态，享受内心的宁静。',
        '🍃 有时候，平淡也是一种幸福。',
        '🌿 心如止水，方能静观世界，享受这份安宁。',
        '💫 平静心态能让我们更清晰地思考。'
    ],
    'sad': [
        '💜 想哭就哭吧，释放出来，心情会好很多。',
        '💙 悲伤是暂时的，阳光会在风雨后出现。',
        '💝 记住，你并不孤单，有人关心着你。',
        '💛 给自己一点时间，明天会更好！'
    ],
    'surprise': [
        '🎁 惊喜！看来今天有特别的事情呢！',
        '✨ 生活中的惊喜让人难忘，享受这份美好！',
        '🎊 惊喜让生活充满乐趣，保持好奇！',
        '🌟 意外的惊喜，好好享受这一刻！'
    ]
};

// 初始化
document.addEventListener('DOMContentLoaded', () => {
    initEventListeners();
    loadModels();
    checkAuthStatus();
    loadHistory();
});

// 初始化事件监听
function initEventListeners() {
    // 上传区域
    elements.uploadArea.addEventListener('click', () => elements.fileInput.click());
    elements.uploadBtn.addEventListener('click', () => elements.fileInput.click());
    elements.fileInput.addEventListener('change', handleFileSelect);
    elements.removeBtn.addEventListener('click', removeFile);
    
    // 拖拽上传
    elements.uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        elements.uploadArea.classList.add('dragover');
    });
    elements.uploadArea.addEventListener('dragleave', () => {
        elements.uploadArea.classList.remove('dragover');
    });
    elements.uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        elements.uploadArea.classList.remove('dragover');
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleDroppedFile(files[0]);
        }
    });
    
    // 分析按钮
    elements.analyzeBtn.addEventListener('click', analyzeAudio);
    
    // 认证相关
    elements.loginBtn.addEventListener('click', openLoginModal);
    elements.closeLoginModal.addEventListener('click', closeLoginModal);
    elements.registerLink.addEventListener('click', toggleAuthMode);
    elements.authForm.addEventListener('submit', handleAuthSubmit);
    
    // 个人中心
    elements.profileBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        openProfileModal();
    });
    
    elements.historyBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        openHistoryModal();
    });
    
    elements.logoutBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        logout();
    });
    
    elements.closeProfileModal.addEventListener('click', closeProfileModal);
    elements.profileLogoutBtn.addEventListener('click', logout);
    
    // 账号管理：头像上传
    elements.avatarContainer.addEventListener('click', () => elements.avatarInput.click());
    elements.avatarInput.addEventListener('change', handleAvatarUpload);
    
    // 账号管理：修改用户名
    elements.changeUsernameForm.addEventListener('submit', handleUsernameChange);
    
    // 账号管理：修改密码
    elements.changePasswordForm.addEventListener('submit', handlePasswordChange);
    
    // 历史记录模态框
    elements.closeHistoryModal.addEventListener('click', closeHistoryModal);

    // 随心言事件
    elements.openLiveModalBtn.addEventListener('click', () => {
        elements.liveModal.style.display = 'flex';
        // 重置随心言结果区和清理音频资源
        elements.liveEmptyState.style.display = 'block';
        elements.liveResultContent.style.display = 'none';
        cleanupAudioResources();
    });
    elements.closeLiveModal.addEventListener('click', () => {
        if (mediaRecorder && mediaRecorder.state !== 'inactive') {
            cancelRecording();
        }
        elements.liveModal.style.display = 'none';
        // 关闭时也清理音频资源
        cleanupAudioResources();
    });
    elements.recordBtn.addEventListener('click', startRecording);
    elements.stopBtn.addEventListener('click', stopRecording);
    elements.cancelBtn.addEventListener('click', cancelRecording);
    
    // 下载按钮事件监听
    const downloadAudioBtn = document.getElementById('downloadAudioBtn');
    if (downloadAudioBtn) {
        downloadAudioBtn.addEventListener('click', downloadAudio);
    }
    
    // 设为每日心情按钮事件监听
    if (elements.setDailyMoodBtn) {
        elements.setDailyMoodBtn.addEventListener('click', setDailyMood);
    }

    if (elements.openTrendModalBtn) {
        elements.openTrendModalBtn.addEventListener('click', openTrendModal);
    }

    if (elements.closeTrendModal) {
        elements.closeTrendModal.addEventListener('click', closeTrendModal);
    }

    document.querySelectorAll('.trend-period-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.trend-period-btn').forEach(el => el.classList.remove('active'));
            btn.classList.add('active');
            activeTrendPeriod = btn.dataset.period || 'week';
            loadEmotionTrends(activeTrendPeriod);
        });
    });

    document.querySelectorAll('.history-tab').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.history-tab').forEach(el => el.classList.remove('active'));
            btn.classList.add('active');
            activeHistoryTab = btn.dataset.historyTab || 'analysis';
            updateHistoryModalContent();
        });
    });
    
    // 点击模态框外部关闭
    elements.loginModal.addEventListener('click', (e) => {
        if (e.target === elements.loginModal) closeLoginModal();
    });
    elements.profileModal.addEventListener('click', (e) => {
        if (e.target === elements.profileModal) closeProfileModal();
    });
    elements.historyModal.addEventListener('click', (e) => {
        if (e.target === elements.historyModal) closeHistoryModal();
    });
    if (elements.trendModal) {
        elements.trendModal.addEventListener('click', (e) => {
            if (e.target === elements.trendModal) closeTrendModal();
        });
    }
    
    // 点击用户信息显示/隐藏下拉菜单
    elements.userInfo.addEventListener('click', (e) => {
        e.stopPropagation();
        const profile = document.getElementById('userProfile');
        profile.classList.toggle('active');
    });
    
    // 点击其他地方关闭下拉菜单
    document.addEventListener('click', () => {
        const profile = document.getElementById('userProfile');
        if (profile.classList.contains('active')) {
            profile.classList.remove('active');
        }
    });
}

// 处理文件选择
function handleFileSelect(e) {
    const file = e.target.files[0];
    if (file) {
        currentFile = file;
        displayFileInfo(file);
        updateAnalyzeButton();
    }
}

// 处理拖拽文件
function handleDroppedFile(file) {
    if (file.type.startsWith('audio/')) {
        currentFile = file;
        displayFileInfo(file);
        updateAnalyzeButton();
    } else {
        showToast('请上传音频文件', 'error');
    }
}

// 显示文件信息
function displayFileInfo(file) {
    elements.fileName.textContent = file.name;
    elements.fileSize.textContent = formatFileSize(file.size);
    elements.fileInfo.style.display = 'block';
}

// 格式化文件大小
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

// 移除文件
function removeFile() {
    currentFile = null;
    elements.fileInfo.style.display = 'none';
    elements.fileInput.value = '';
    updateAnalyzeButton();
}

// 更新分析按钮状态
function updateAnalyzeButton() {
    elements.analyzeBtn.disabled = !currentFile;
}

// 加载模型列表
async function loadModels() {
    try {
        const response = await fetch(`${API_URL}/models`);
        const data = await response.json();
        if (data.success) {
            renderModelList(data.models);
        }
    } catch (error) {
        console.error('加载模型列表失败:', error);
    }
}

// 渲染模型列表
function renderModelList(models) {
    elements.modelList.innerHTML = '';
    models.forEach(model => {
        const item = document.createElement('div');
        item.className = `model-item ${selectedModel === model.id ? 'selected' : ''}`;
        item.innerHTML = `
            <div class="model-name">${model.name}</div>
            <div class="model-desc">${model.description}</div>
        `;
        item.addEventListener('click', () => {
            selectedModel = model.id;
            document.querySelectorAll('.model-item').forEach(el => el.classList.remove('selected'));
            item.classList.add('selected');
        });
        elements.modelList.appendChild(item);
    });
}

// 添加超时功能的 fetch
async function fetchWithTimeout(resource, options = {}, timeout = 180000) {
    const controller = new AbortController();
    const id = setTimeout(() => controller.abort(), timeout);
    
    try {
        const response = await fetch(resource, {
            ...options,
            signal: controller.signal
        });
        clearTimeout(id);
        return response;
    } catch (error) {
        clearTimeout(id);
        throw error;
    }
}

// 分析音频
async function analyzeAudio() {
    if (!currentFile) return;
    
    showLoading(true);
    
    const formData = new FormData();
    formData.append('audio', currentFile);
    formData.append('model', selectedModel);
    
    try {
        const headers = {};
        if (accessToken) {
            headers['Authorization'] = `Bearer ${accessToken}`;
        }
        
        const response = await fetchWithTimeout(`${API_URL}/predict`, {
            method: 'POST',
            headers: headers,
            body: formData
        }, 180000);
        
        const result = await response.json();
        
        if (result.success) {
            displayResults(result);
            loadHistory();
        } else {
            showToast(result.error || '分析失败', 'error');
        }
    } catch (error) {
        console.error('分析请求失败:', error);
        if (error.name === 'AbortError') {
            showToast('分析超时，请重试', 'error');
        } else {
            showToast('分析请求失败，请检查服务器连接', 'error');
        }
    } finally {
        showLoading(false);
    }
}

// 显示结果
function displayResults(result) {
    elements.resultsSection.style.display = 'grid';
    
    // 情感图标和名称
    elements.emotionIcon.textContent = emotionIcons[result.emotion] || '❓';
    elements.emotionName.textContent = getEmotionChineseName(result.emotion);
    elements.emotionConfidence.textContent = `置信度: ${(result.confidence * 100).toFixed(1)}%`;
    
    // 结果类型
    elements.resultType.textContent = getResultTypeText(result.result_type);
    elements.resultType.className = `result-type ${result.result_type}`;
    
    // 显示语录
    const quoteElement = document.getElementById('emotionQuote');
    const quoteTextElement = document.getElementById('emotionQuoteText');
    if (result.quote && quoteElement && quoteTextElement) {
        quoteTextElement.textContent = result.quote;
        quoteElement.style.display = 'block';
    } else if (quoteElement) {
        quoteElement.style.display = 'none';
    }
    
    // 概率分布图
    renderProbabilityChart(result.probabilities);
    
    // 雷达图
    renderRadarChart(result.probabilities);
    
    // 详细信息
    renderInfoList(result);
}

// 获取情感中文名称
function getEmotionChineseName(emotion) {
    const names = {
        'angry': '愤怒',
        'disgust': '厌恶',
        'fear': '恐惧',
        'happy': '快乐',
        'neutral': '中性',
        'sad': '悲伤',
        'surprise': '惊讶'
    };
    return names[emotion] || emotion;
}

// 获取结果类型文本
function getResultTypeText(type) {
    const texts = {
        'confident': '✓ 结果可靠',
        'uncertain': '⚠️ 结果不确定',
        'unrecognized': '❌ 无法识别'
    };
    return texts[type] || type;
}

// 渲染概率分布图
function renderProbabilityChart(probabilities) {
    if (elements.probabilityChart.chart) {
        elements.probabilityChart.chart.destroy();
    }
    
    const labels = Object.keys(probabilities).map(getEmotionChineseName);
    const data = Object.values(probabilities);
    const colors = Object.keys(probabilities).map(key => emotionColors[key] || '#666');
    
    elements.probabilityChart.chart = new Chart(elements.probabilityChart, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: colors,
                borderWidth: 0,
                borderRadius: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 1,
                    ticks: {
                        callback: (value) => (value * 100).toFixed(0) + '%'
                    }
                }
            }
        }
    });
}

// 渲染雷达图
function renderRadarChart(probabilities) {
    if (elements.radarChart.chart) {
        elements.radarChart.chart.destroy();
    }
    
    const labels = Object.keys(probabilities).map(getEmotionChineseName);
    const data = Object.values(probabilities);
    
    elements.radarChart.chart = new Chart(elements.radarChart, {
        type: 'radar',
        data: {
            labels: labels,
            datasets: [{
                label: '概率',
                data: data,
                backgroundColor: 'rgba(102, 126, 234, 0.2)',
                borderColor: 'rgba(102, 126, 234, 1)',
                borderWidth: 2,
                pointBackgroundColor: 'rgba(102, 126, 234, 1)'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                r: {
                    beginAtZero: true,
                    max: 1,
                    ticks: {
                        callback: (value) => (value * 100).toFixed(0) + '%'
                    }
                }
            }
        }
    });
}

// 渲染详细信息列表
function renderInfoList(result) {
    elements.infoList.innerHTML = `
        <div class="info-item">
            <span class="info-label">使用模型</span>
            <span class="info-value">${selectedModel}</span>
        </div>
        <div class="info-item">
            <span class="info-label">识别情感</span>
            <span class="info-value">${getEmotionChineseName(result.emotion)}</span>
        </div>
        <div class="info-item">
            <span class="info-label">置信度</span>
            <span class="info-value">${(result.confidence * 100).toFixed(1)}%</span>
        </div>
        <div class="info-item">
            <span class="info-label">结果状态</span>
            <span class="info-value">${getResultTypeText(result.result_type)}</span>
        </div>
    `;
}

// 加载历史记录
async function loadHistory() {
    try {
        const headers = {};
        if (accessToken) {
            headers['Authorization'] = `Bearer ${accessToken}`;
        }
        
        const response = await fetch(`${API_URL}/history`, {
            headers: headers
        });
        
        const data = await response.json();
        if (data.success) {
            cachedAnalysisHistory = data.history || [];
            cachedDailyMoodHistory = data.daily_moods || [];
            renderHistory(cachedAnalysisHistory);
            // 更新个人中心的分析次数
            if (currentUsername) {
                elements.analysisCount.textContent = cachedAnalysisHistory.length;
            }
        }
    } catch (error) {
        console.error('加载历史记录失败:', error);
    }
}

// 渲染历史记录
function renderHistory(history) {
    // 主页面的历史记录列表已隐藏，仅在需要时更新数据
    if (elements.historyList) {
        if (history.length === 0) {
            elements.historyList.innerHTML = '<p class="empty-history">暂无历史记录</p>';
            return;
        }
        
        elements.historyList.innerHTML = history.map(item => {
            // 兼容不同的时间戳字段名
            const timestamp = item.timestamp || item.created_at || item.result?.timestamp;
            const emotion = item.emotion || item.result?.emotion;
            const confidence = item.confidence || item.result?.confidence;
            const filename = item.filename;
            
            return `
                <div class="history-item">
                    <div class="history-emotion">${emotionIcons[emotion] || '❓'}</div>
                    <div class="history-details">
                        <div class="history-filename">${filename}</div>
                        <div class="history-meta">
                            <span>${getEmotionChineseName(emotion)}</span>
                            <span>${formatTimestamp(timestamp)}</span>
                        </div>
                    </div>
                    <div class="history-confidence">${(confidence * 100).toFixed(1)}%</div>
                </div>
            `;
        }).join('');
    }
}

// 渲染模态框中的历史记录
function renderModalHistory(history) {
    if (history.length === 0) {
        elements.historyContent.innerHTML = '<p class="empty-history">暂无历史记录</p>';
        return;
    }
    
    elements.historyContent.innerHTML = `
        <div class="history-list">
            ${history.map(item => {
                // 兼容不同的时间戳字段名
                const timestamp = item.timestamp || item.created_at || item.result?.timestamp;
                const emotion = item.emotion || item.result?.emotion;
                const confidence = item.confidence || item.result?.confidence;
                const filename = item.filename;
                
                return `
                    <div class="history-item">
                        <div class="history-emotion">${emotionIcons[emotion] || '❓'}</div>
                        <div class="history-details">
                            <div class="history-filename">${filename}</div>
                            <div class="history-meta">
                                <span>${getEmotionChineseName(emotion)}</span>
                                <span>${formatTimestamp(timestamp)}</span>
                            </div>
                        </div>
                        <div class="history-confidence">${(confidence * 100).toFixed(1)}%</div>
                    </div>
                `;
            }).join('')}
        </div>
    `;
}

// 渲染模态框中的每日心情记录
function renderModalDailyMoods(moods) {
    if (!accessToken) {
        elements.historyContent.innerHTML = '<p class="empty-history">登录后可查看每日心情记录</p>';
        return;
    }

    if (!moods || moods.length === 0) {
        elements.historyContent.innerHTML = '<p class="empty-history">暂无每日心情记录</p>';
        return;
    }

    elements.historyContent.innerHTML = `
        <div class="history-list">
            ${moods.map(item => {
                const emotion = item.emotion;
                const confidence = item.confidence || 0;
                return `
                    <div class="history-item daily-mood-record">
                        <div class="history-emotion">${emotionIcons[emotion] || '❓'}</div>
                        <div class="history-details">
                            <div class="history-filename">${item.date} 的每日心情</div>
                            <div class="history-meta">
                                <span>${getEmotionChineseName(emotion)}</span>
                                <span>${item.created_at ? formatTimestamp(item.created_at) : '手动设置'}</span>
                            </div>
                        </div>
                        <div class="history-confidence">${confidence ? (confidence * 100).toFixed(1) + '%' : '--'}</div>
                    </div>
                `;
            }).join('')}
        </div>
    `;
}

function updateHistoryModalContent() {
    if (activeHistoryTab === 'daily') {
        elements.historyCount.textContent = `共 ${cachedDailyMoodHistory.length} 条每日心情记录`;
        renderModalDailyMoods(cachedDailyMoodHistory);
    } else {
        elements.historyCount.textContent = `共 ${cachedAnalysisHistory.length} 条分析记录`;
        renderModalHistory(cachedAnalysisHistory);
    }
}

// 格式化时间戳
function formatTimestamp(timestamp) {
    if (!timestamp) return '未知时间';
    
    // 处理 SQLite 的日期格式 (2024-05-22 08:00:00) 为标准的 ISO 格式以确保时区正确解析
    let dateStr = timestamp;
    if (typeof timestamp === 'string' && !timestamp.includes('T') && !timestamp.includes('Z')) {
        // 如果是 "YYYY-MM-DD HH:MM:SS" 格式，转换为 UTC ISO 格式
        dateStr = timestamp.replace(' ', 'T') + 'Z';
    }
    
    const date = new Date(dateStr);
    
    // 检查日期是否有效
    if (isNaN(date.getTime())) return '无效时间';
    
    return date.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// 检查认证状态
function checkAuthStatus() {
    if (accessToken && currentUsername) {
        showLoggedIn();
    } else {
        showGuestMode();
    }
}

// 显示登录状态
function showLoggedIn() {
    elements.guestMode.style.display = 'none';
    elements.loggedIn.style.display = 'block';
    elements.username.textContent = currentUsername;
    if (elements.openTrendModalBtn) {
        elements.openTrendModalBtn.style.display = 'flex';
    }
    loadProfile();
    fetchDailyMood();
}

// 显示游客模式
function showGuestMode() {
    elements.guestMode.style.display = 'flex';
    elements.loggedIn.style.display = 'none';
    elements.dailyMood.style.display = 'none';
    if (elements.openTrendModalBtn) {
        elements.openTrendModalBtn.style.display = 'none';
    }
}

// 加载用户信息
async function loadProfile() {
    if (!accessToken) return;
    
    try {
        const response = await fetch(`${API_URL}/profile`, {
            headers: {
                'Authorization': `Bearer ${accessToken}`
            }
        });
        
        const data = await response.json();
        if (data.success) {
            elements.analysisCount.textContent = data.analysis_count;
            
            // 更新头像
            if (data.avatar) {
                elements.profileAvatar.src = data.avatar;
                elements.profileAvatar.style.display = 'block';
                elements.avatarPlaceholder.style.display = 'none';
                
                // 同时更新顶栏图标
                if (elements.userIcon) {
                    elements.userIcon.innerHTML = `<img src="${data.avatar}" style="width: 24px; height: 24px; border-radius: 50%; object-fit: cover;">`;
                }
            } else {
                elements.profileAvatar.style.display = 'none';
                elements.avatarPlaceholder.style.display = 'flex';
                if (elements.userIcon) {
                    elements.userIcon.innerHTML = '👤';
                }
            }
        }
    } catch (error) {
        console.error('加载用户信息失败:', error);
    }
}

// 处理头像上传
async function handleAvatarUpload(e) {
    const file = e.target.files[0];
    if (!file) return;
    
    const formData = new FormData();
    formData.append('avatar', file);
    
    try {
        const response = await fetch(`${API_URL}/profile/update-avatar`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${accessToken}`
            },
            body: formData
        });
        
        const data = await response.json();
        if (data.success) {
            showToast('头像更新成功', 'success');
            loadProfile(); // 重新加载以更新 UI
        } else {
            showToast(data.error, 'error');
        }
    } catch (error) {
        showToast('头像上传失败', 'error');
    }
}

// 处理修改用户名
async function handleUsernameChange(e) {
    e.preventDefault();
    const newUsername = elements.newUsername.value.trim();
    
    if (!newUsername) {
        showToast('用户名不能为空', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/profile/update-username`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${accessToken}`
            },
            body: JSON.stringify({ new_username: newUsername })
        });
        
        const data = await response.json();
        if (data.success) {
            showToast('用户名修改成功', 'success');
            elements.newUsername.value = '';
            
            // 更新本地存储和 UI
            currentUsername = newUsername;
            localStorage.setItem('username', newUsername);
            
            // 更新页面上的用户名显示
            const usernameDisplays = document.querySelectorAll('#usernameDisplay, #profileUsername');
            usernameDisplays.forEach(el => {
                if (el) el.textContent = newUsername;
            });
            
            // 重新加载个人资料以确保同步
            loadProfile();
        } else {
            showToast(data.error, 'error');
        }
    } catch (error) {
        showToast('用户名修改失败', 'error');
    }
}

// 处理修改密码
async function handlePasswordChange(e) {
    e.preventDefault();
    const newPassword = elements.newPassword.value;
    
    if (newPassword.length < 6) {
        showToast('新密码长度至少6位', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/profile/update-password`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${accessToken}`
            },
            body: JSON.stringify({ new_password: newPassword })
        });
        
        const data = await response.json();
        if (data.success) {
            showToast('密码修改成功', 'success');
            elements.newPassword.value = '';
        } else {
            showToast(data.error, 'error');
        }
    } catch (error) {
        showToast('密码修改失败', 'error');
    }
}

// 打开登录模态框
function openLoginModal() {
    elements.modalTitle.textContent = '登录';
    elements.submitBtn.textContent = '登录';
    elements.authSwitch.innerHTML = '还没有账号？<a href="#" id="registerLink">立即注册</a>';
    elements.authEmail.style.display = 'none';
    elements.emailLabel.style.display = 'none';
    elements.authUsername.value = '';
    elements.authPassword.value = '';
    elements.authEmail.value = '';
    elements.loginModal.style.display = 'flex';
    
    // 重新绑定注册链接事件
    setTimeout(() => {
        document.getElementById('registerLink').addEventListener('click', toggleAuthMode);
    }, 100);
}

// 关闭登录模态框
function closeLoginModal() {
    elements.loginModal.style.display = 'none';
}

// 切换登录/注册模式
function toggleAuthMode(e) {
    e.preventDefault();
    
    if (elements.modalTitle.textContent === '登录') {
        elements.modalTitle.textContent = '注册';
        elements.submitBtn.textContent = '注册';
        elements.authSwitch.innerHTML = '已有账号？<a href="#" id="registerLink">立即登录</a>';
        elements.authEmail.style.display = 'block';
        elements.emailLabel.style.display = 'block';
    } else {
        elements.modalTitle.textContent = '登录';
        elements.submitBtn.textContent = '登录';
        elements.authSwitch.innerHTML = '还没有账号？<a href="#" id="registerLink">立即注册</a>';
        elements.authEmail.style.display = 'none';
        elements.emailLabel.style.display = 'none';
    }
    
    // 重新绑定事件
    setTimeout(() => {
        document.getElementById('registerLink').addEventListener('click', toggleAuthMode);
    }, 100);
}

// 处理登录/注册提交
async function handleAuthSubmit(e) {
    e.preventDefault();
    
    const username = elements.authUsername.value.trim();
    const password = elements.authPassword.value;
    const email = elements.authEmail.value.trim();
    
    const isRegister = elements.modalTitle.textContent === '注册';
    const url = isRegister ? `${API_URL}/register` : `${API_URL}/login`;
    
    try {
        const response = await fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                username,
                password,
                email: isRegister ? email : undefined
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            if (isRegister) {
                showToast('注册成功，请登录', 'success');
                toggleAuthMode({ preventDefault: () => {} });
            } else {
                // 保存令牌
                accessToken = data.access_token;
                currentUsername = data.username;
                localStorage.setItem('accessToken', accessToken);
                localStorage.setItem('username', currentUsername);
                
                showToast('登录成功', 'success');
                closeLoginModal();
                showLoggedIn();
                loadHistory();
            }
        } else {
            showToast(data.error, 'error');
        }
    } catch (error) {
        console.error('认证请求失败:', error);
        showToast('请求失败，请检查服务器连接', 'error');
    }
}

// 打开个人中心
function openProfileModal() {
    elements.profileUsername.textContent = currentUsername;
    elements.profileModal.style.display = 'flex';
}

// 关闭个人中心
function closeProfileModal() {
    elements.profileModal.style.display = 'none';
}

// 打开历史记录模态框
async function openHistoryModal() {
    try {
        const headers = {};
        if (accessToken) {
            headers['Authorization'] = `Bearer ${accessToken}`;
        }
        
        const response = await fetch(`${API_URL}/history`, { headers });
        const data = await response.json();
        
        if (data.success) {
            cachedAnalysisHistory = data.history || [];
            cachedDailyMoodHistory = data.daily_moods || [];
            activeHistoryTab = 'analysis';
            document.querySelectorAll('.history-tab').forEach(btn => {
                btn.classList.toggle('active', btn.dataset.historyTab === 'analysis');
            });
            updateHistoryModalContent();
        }
    } catch (error) {
        console.error('加载历史记录失败:', error);
        elements.historyContent.innerHTML = '<p class="empty-history">加载失败</p>';
    }
    
    elements.historyModal.style.display = 'flex';
}

// 关闭历史记录模态框
function closeHistoryModal() {
    elements.historyModal.style.display = 'none';
}

async function openTrendModal() {
    if (!accessToken) {
        showToast('请先登录后查看情绪趋势', 'error');
        return;
    }

    elements.trendModal.style.display = 'flex';
    setTimeout(() => {
        if (trendLineChart) trendLineChart.resize();
        if (trendBarChart) trendBarChart.resize();
    }, 50);
    loadEmotionTrends(activeTrendPeriod);
}

function closeTrendModal() {
    elements.trendModal.style.display = 'none';
}

async function loadEmotionTrends(period = 'week') {
    if (!accessToken) return;

    try {
        elements.trendSummary.textContent = '正在载入趋势...';
        const response = await fetch(`${API_URL}/emotion-trends?period=${period}`, {
            headers: {
                'Authorization': `Bearer ${accessToken}`
            }
        });
        
        if (!response.ok) {
            if (response.status === 404) {
                elements.trendSummary.textContent = '服务器内部错误: API接口未找到，请检查后端服务';
            } else if (response.status === 401) {
                elements.trendSummary.textContent = '登录已过期，请重新登录';
            } else {
                elements.trendSummary.textContent = `服务器内部错误: HTTP ${response.status}`;
            }
            return;
        }
        
        const data = await response.json();

        if (data.success) {
            renderEmotionTrendReport(data.report);
        } else {
            elements.trendSummary.textContent = data.error || '趋势加载失败';
        }
    } catch (error) {
        console.error('加载情绪趋势失败:', error);
        elements.trendSummary.textContent = '趋势加载失败，请稍后重试';
    }
}

function renderEmotionTrendReport(report) {
    const summary = report.summary || {};
    const periodName = report.period === 'month' ? '近30天' : '近7天';
    const topEmotionText = summary.top_emotion_cn ? `主要情绪：${summary.top_emotion_cn}` : '暂无主要情绪';
    const scoreText = summary.average_score === null || summary.average_score === undefined
        ? '平均分：--'
        : `平均分：${summary.average_score}`;
    elements.trendSummary.textContent = `${periodName} · 分析 ${summary.analysis_count || 0} 次 · 每日心情 ${summary.daily_mood_count || 0} 天 · ${topEmotionText} · ${scoreText}`;

    renderTrendLineChart(report);
    renderTrendBarChart(report);
}

function renderTrendLineChart(report) {
    if (!window.echarts || !elements.trendLineChart) return;

    if (!trendLineChart) {
        trendLineChart = echarts.init(elements.trendLineChart);
    }

    const labels = report.labels || [];
    const analysisScores = (report.analysis_series || []).map(item => item.score);
    const dailyScores = (report.daily_moods || []).map(item => item.score);

    trendLineChart.setOption({
        tooltip: {
            trigger: 'axis',
            formatter: params => {
                const date = params[0]?.axisValue || '';
                const lines = params.map(item => `${item.marker}${item.seriesName}: ${item.value === null || item.value === undefined ? '--' : item.value}`).join('<br>');
                return `${date}<br>${lines}<br><span style="color:#718096">-2低落/紧张，0平静，2积极</span>`;
            }
        },
        legend: {
            data: ['分析记录', '每日心情'],
            top: 0
        },
        grid: {
            top: 45,
            right: 20,
            bottom: 35,
            left: 40
        },
        xAxis: {
            type: 'category',
            data: labels.map(date => date.slice(5)),
            boundaryGap: false
        },
        yAxis: {
            type: 'value',
            min: -2,
            max: 2,
            splitNumber: 4
        },
        series: [
            {
                name: '分析记录',
                type: 'line',
                data: analysisScores,
                smooth: true,
                connectNulls: false,
                symbolSize: 8,
                lineStyle: { width: 3, color: '#667eea' },
                itemStyle: { color: '#667eea' },
                areaStyle: { color: 'rgba(102,126,234,0.12)' }
            },
            {
                name: '每日心情',
                type: 'line',
                data: dailyScores,
                smooth: true,
                connectNulls: false,
                symbolSize: 8,
                lineStyle: { width: 3, color: '#f59e0b' },
                itemStyle: { color: '#f59e0b' }
            }
        ]
    });
}

function renderTrendBarChart(report) {
    if (!window.echarts || !elements.trendBarChart) return;

    if (!trendBarChart) {
        trendBarChart = echarts.init(elements.trendBarChart);
    }

    const counts = report.emotion_counts || {};
    const emotions = ['happy', 'neutral', 'surprise', 'sad', 'fear', 'angry'];

    trendBarChart.setOption({
        tooltip: {
            trigger: 'axis',
            axisPointer: { type: 'shadow' },
            formatter: params => {
                const item = params[0];
                return `${item.name}<br>${item.marker}次数：${item.value}`;
            }
        },
        grid: {
            top: 20,
            right: 20,
            bottom: 35,
            left: 45
        },
        xAxis: {
            type: 'category',
            data: emotions.map(getEmotionChineseName)
        },
        yAxis: {
            type: 'value',
            minInterval: 1
        },
        series: [{
            type: 'bar',
            data: emotions.map(emotion => ({
                value: counts[emotion] || 0,
                itemStyle: {
                    color: emotionColors[emotion] || '#667eea',
                    borderRadius: [6, 6, 0, 0]
                }
            })),
            barWidth: '52%'
        }]
    });
}

// 退出登录
function logout() {
    accessToken = null;
    currentUsername = null;
    localStorage.removeItem('accessToken');
    localStorage.removeItem('username');
    showGuestMode();
    showToast('已退出登录', 'info');
    closeProfileModal();
    closeHistoryModal();
    closeTrendModal();
    // 清空下拉菜单状态
    const profile = document.getElementById('userProfile');
    if (profile.classList.contains('active')) {
        profile.classList.remove('active');
    }
}

// --- 随心言 (实时录音) 逻辑 ---

// 创建 WAV 文件 Blob
function createWavBlob(chunks) {
    if (!chunks || chunks.length === 0) {
        return null;
    }
    
    // 合并所有音频数据
    const totalLength = chunks.reduce((acc, chunk) => acc + chunk.length, 0);
    const audioData = new Float32Array(totalLength);
    let offset = 0;
    for (const chunk of chunks) {
        audioData.set(chunk, offset);
        offset += chunk.length;
    }
    
    // 转换为 16-bit PCM
    const pcmData = new Int16Array(audioData.length);
    for (let i = 0; i < audioData.length; i++) {
        const s = Math.max(-1, Math.min(1, audioData[i]));
        pcmData[i] = s < 0 ? s * 0x8000 : s * 0x7FFF;
    }
    
    // WAV 文件头
    const wavHeader = new ArrayBuffer(44);
    const view = new DataView(wavHeader);
    
    const sampleRate = 44100;
    const numChannels = 1;
    const bitsPerSample = 16;
    const byteRate = sampleRate * numChannels * bitsPerSample / 8;
    const blockAlign = numChannels * bitsPerSample / 8;
    const dataSize = pcmData.byteLength;
    const fileSize = 36 + dataSize;
    
    // RIFF header
    writeString(view, 0, 'RIFF');
    view.setUint32(4, fileSize, true);
    writeString(view, 8, 'WAVE');
    
    // fmt subchunk
    writeString(view, 12, 'fmt ');
    view.setUint32(16, 16, true); // Subchunk1Size (16 for PCM)
    view.setUint16(20, 1, true);  // AudioFormat (1 = PCM)
    view.setUint16(22, numChannels, true);
    view.setUint32(24, sampleRate, true);
    view.setUint32(28, byteRate, true);
    view.setUint16(32, blockAlign, true);
    view.setUint16(34, bitsPerSample, true);
    
    // data subchunk
    writeString(view, 36, 'data');
    view.setUint32(40, dataSize, true);
    
    function writeString(view, offset, string) {
        for (let i = 0; i < string.length; i++) {
            view.setUint8(offset + i, string.charCodeAt(i));
        }
    }
    
    // 合并 header 和 data
    const wavBlob = new Blob([wavHeader, pcmData.buffer], { type: 'audio/wav' });
    return wavBlob;
}

// 开始录音
async function startRecording() {
    try {
        // 设置音频约束
        const constraints = { 
            audio: {
                channelCount: 1,
                sampleRate: 44100,
                echoCancellation: true,
                noiseSuppression: true
            } 
        };
        
        const stream = await navigator.mediaDevices.getUserMedia(constraints);
        
        // 使用 Web Audio API 来录制 WAV 格式
        const audioContext = new (window.AudioContext || window.webkitAudioContext)({ sampleRate: 44100 });
        const sourceNode = audioContext.createMediaStreamSource(stream);
        const recorder = audioContext.createScriptProcessor(4096, 1, 1);
        
        // 创建 waveChunks 数组用于存储 Float32Array 数据
        const waveChunks = [];
        recorder.onaudioprocess = (e) => {
            if (mediaRecorder && mediaRecorder.state === 'recording') {
                const floatData = e.inputBuffer.getChannelData(0);
                waveChunks.push(new Float32Array(floatData));
            }
        };
        
        sourceNode.connect(recorder);
        recorder.connect(audioContext.destination);
        
        // 选择最佳支持的音频格式
        let options = {};
        if (MediaRecorder.isTypeSupported('audio/wav')) {
            options = { mimeType: 'audio/wav' };
        } else if (MediaRecorder.isTypeSupported('audio/webm;codecs=opus')) {
            options = { mimeType: 'audio/webm;codecs=opus' };
        } else if (MediaRecorder.isTypeSupported('audio/webm')) {
            options = { mimeType: 'audio/webm' };
        }
        
        console.log("[DEBUG] 使用 MediaRecorder 配置:", options);
        mediaRecorder = new MediaRecorder(stream, options);
        mediaRecorder.audioContext = audioContext;
        mediaRecorder.sourceNode = sourceNode;
        mediaRecorder.recorder = recorder;
        mediaRecorder.waveChunks = waveChunks;
        audioChunks = [];
        
        mediaRecorder.ondataavailable = (event) => {
            audioChunks.push(event.data);
        };
        
        mediaRecorder.onstop = async () => {
            if (audioChunks.length > 0 && !audioChunks.isCanceled) {
                // 停止流
                stream.getTracks().forEach(track => track.stop());
                
                // 始终使用 WAV 格式
                const mimeType = 'audio/wav';
                
                // 使用 Web Audio API 录制的 Float32Array 数据生成 WAV
                const waveChunks = mediaRecorder.waveChunks || [];
                const wavBlob = createWavBlob(waveChunks);
                
                if (!wavBlob) {
                    showToast('录音处理失败，请重试', 'error');
                    return;
                }
                
                const file = new File([wavBlob], `live_record_${Date.now()}.wav`, { type: 'audio/wav' });
                
                console.log("[DEBUG] 录音文件已准备:", file.name, "MIME:", mimeType, "大小:", file.size);
                
                // 保存音频Blob和文件信息，用于播放和下载
                currentAudioBlob = wavBlob;
                currentAudioFile = file;
                
                // 显示音频播放器和下载按钮
                displayAudioPlayer();
                
                // 分析音频
                analyzeFile(file);
            }
        };
        
        // 开始录制
        mediaRecorder.start();
        
        // UI 更新
        elements.liveModal.classList.add('recording');
        elements.liveStatus.textContent = '正在录音...';
        elements.recordHint.textContent = '正在倾听您的声音';
        elements.liveActions.style.display = 'flex';
        elements.recordBtn.disabled = true;
        
        // 启动可视化
        startVisualizer(stream);
        
    } catch (err) {
        console.error('无法开启麦克风:', err);
        showToast('无法访问麦克风，请检查权限设置', 'error');
    }
}

// 停止并分析
function stopRecording() {
    if (mediaRecorder && mediaRecorder.state !== 'inactive') {
        audioChunks.isCanceled = false;
        mediaRecorder.stop();
        resetRecordUI();
    }
}

// 取消录音
function cancelRecording() {
    if (mediaRecorder && mediaRecorder.state !== 'inactive') {
        audioChunks.isCanceled = true;
        audioChunks = [];
        mediaRecorder.stop();
        resetRecordUI();
        // 清理音频资源
        cleanupAudioResources();
        // 重置随心言结果区
        elements.liveEmptyState.style.display = 'block';
        elements.liveResultContent.style.display = 'none';
    }
}

// 重置录音 UI
function resetRecordUI() {
    elements.liveModal.classList.remove('recording');
    elements.liveStatus.textContent = '等待开始...';
    elements.recordHint.textContent = '点击开始录音';
    elements.liveActions.style.display = 'none';
    elements.recordBtn.disabled = false;
    
    if (animationId) {
        cancelAnimationFrame(animationId);
    }
}

// 显示音频播放器
function displayAudioPlayer() {
    if (!currentAudioBlob) return;
    
    // 创建音频URL
    if (currentAudioUrl) {
        URL.revokeObjectURL(currentAudioUrl);
    }
    currentAudioUrl = URL.createObjectURL(currentAudioBlob);
    
    // 设置音频播放器
    const audioPlayer = document.getElementById('liveAudioPlayer');
    if (audioPlayer) {
        audioPlayer.src = currentAudioUrl;
        audioPlayer.load();
    }
    
    // 显示播放器区域
    const audioSection = document.getElementById('audioPlayerSection');
    if (audioSection) {
        audioSection.style.display = 'block';
    }
}

// 下载音频
function downloadAudio() {
    if (!currentAudioFile) {
        showToast('没有可下载的音频', 'error');
        return;
    }
    
    // 创建一个临时的下载链接
    const downloadUrl = URL.createObjectURL(currentAudioBlob);
    const downloadLink = document.createElement('a');
    downloadLink.href = downloadUrl;
    downloadLink.download = currentAudioFile.name;
    
    // 添加到body并触发点击
    document.body.appendChild(downloadLink);
    downloadLink.click();
    document.body.removeChild(downloadLink);
    
    // 清理URL
    URL.revokeObjectURL(downloadUrl);
    
    showToast('音频下载成功', 'success');
}

// 清理音频资源
function cleanupAudioResources() {
    if (currentAudioUrl) {
        URL.revokeObjectURL(currentAudioUrl);
        currentAudioUrl = null;
    }
    currentAudioBlob = null;
    currentAudioFile = null;
    
    // 隐藏播放器区域
    const audioSection = document.getElementById('audioPlayerSection');
    if (audioSection) {
        audioSection.style.display = 'none';
    }
    
    // 重置音频播放器
    const audioPlayer = document.getElementById('liveAudioPlayer');
    if (audioPlayer) {
        audioPlayer.src = '';
    }
}

// 存储当前分析结果（用于设置每日心情）
let currentAnalysisResult = null;

// 获取并显示每日心情
async function fetchDailyMood() {
    if (!accessToken) {
        elements.dailyMood.style.display = 'none';
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/daily-mood/get`, {
            headers: {
                'Authorization': `Bearer ${accessToken}`
            }
        });
        
        const data = await response.json();
        if (data.success && data.mood) {
            displayDailyMood(data.mood);
        } else {
            elements.dailyMood.style.display = 'none';
        }
    } catch (error) {
        console.error('获取每日心情失败:', error);
        elements.dailyMood.style.display = 'none';
    }
}

// 显示每日心情
function displayDailyMood(mood) {
    if (!mood || !mood.emotion) {
        elements.dailyMood.style.display = 'none';
        return;
    }
    
    const icon = emotionIcons[mood.emotion] || '😊';
    const name = emotionChinese[mood.emotion] || mood.emotion;
    
    elements.moodIcon.textContent = icon;
    elements.moodText.textContent = `今日心情: ${name}`;
    elements.dailyMood.style.display = 'flex';
    
    // 设置tooltip内容，随机选择一条语录
    const quotes = emotionQuotes[mood.emotion];
    if (quotes && quotes.length > 0) {
        const randomIndex = Math.floor(Math.random() * quotes.length);
        const tooltipContent = document.getElementById('moodTooltipContent');
        if (tooltipContent) {
            tooltipContent.textContent = quotes[randomIndex];
        }
    }
}

// 设置每日心情
async function setDailyMood() {
    if (!accessToken) {
        showToast('请先登录', 'error');
        return;
    }
    
    if (!currentAnalysisResult) {
        showToast('请先进行情绪分析', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/daily-mood/set`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${accessToken}`
            },
            body: JSON.stringify({
                emotion: currentAnalysisResult.emotion,
                confidence: currentAnalysisResult.confidence
            })
        });
        
        const data = await response.json();
        if (data.success) {
            showToast('今日心情设置成功！', 'success');
            displayDailyMood({
                emotion: currentAnalysisResult.emotion,
                confidence: currentAnalysisResult.confidence
            });
            loadHistory();
            if (elements.trendModal && elements.trendModal.style.display === 'flex') {
                loadEmotionTrends(activeTrendPeriod);
            }
        } else {
            showToast(data.error || '设置失败', 'error');
        }
    } catch (error) {
        console.error('设置每日心情失败:', error);
        showToast('设置失败，请稍后重试', 'error');
    }
}

// 启动频谱可视化
function startVisualizer(stream) {
    audioContext = new (window.AudioContext || window.webkitAudioContext)();
    analyser = audioContext.createAnalyser();
    const source = audioContext.createMediaStreamSource(stream);
    source.connect(analyser);
    
    analyser.fftSize = 256;
    const bufferLength = analyser.frequencyBinCount;
    const dataArray = new Uint8Array(bufferLength);
    
    const canvas = elements.visualizer;
    const ctx = canvas.getContext('2d');
    
    // 设置画布尺寸
    canvas.width = canvas.offsetWidth;
    canvas.height = canvas.offsetHeight;
    
    function draw() {
        animationId = requestAnimationFrame(draw);
        analyser.getByteFrequencyData(dataArray);
        
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        
        const barWidth = (canvas.width / bufferLength) * 2.5;
        let x = 0;
        
        for (let i = 0; i < bufferLength; i++) {
            const barHeight = (dataArray[i] / 255) * canvas.height;
            
            // 渐变色
            const gradient = ctx.createLinearGradient(0, canvas.height, 0, 0);
            gradient.addColorStop(0, '#667eea');
            gradient.addColorStop(1, '#764ba2');
            
            ctx.fillStyle = gradient;
            ctx.fillRect(x, canvas.height - barHeight, barWidth, barHeight);
            
            x += barWidth + 1;
        }
    }
    
    draw();
}

// 在随心言悬浮窗展示结果
function displayLiveResult(data) {
    console.log("[DEBUG] displayLiveResult 被调用", data);
    elements.liveEmptyState.style.display = 'none';
    elements.liveResultContent.style.display = 'block';
    
    // 如果是因为音量太小导致的失败
    if (!data.success && data.error_type === 'low_volume') {
        elements.liveEmotionIcon.textContent = '🤫';
        elements.liveEmotionText.textContent = '听不清';
        elements.liveEmotionText.style.color = '#718096';
        
        elements.liveConfidenceBar.style.width = '0%';
        elements.liveConfidenceText.textContent = '声音太小啦';
        
        // 隐藏语录
        const liveQuoteElement = document.getElementById('liveEmotionQuote');
        if (liveQuoteElement) {
            liveQuoteElement.style.display = 'none';
        }
        
        // 隐藏设为今日心情按钮
        elements.setDailyMoodBtn.style.display = 'none';
        
        // 隐藏图表区，显示提示文字
        const chartContainer = document.querySelector('.result-chart-mini');
        if (chartContainer) {
            chartContainer.innerHTML = `<div class="low-volume-msg" style="height:100%; display:flex; align-items:center; justify-content:center; color:#a0aec0; font-size:14px; text-align:center; padding:20px;">${data.error}</div>`;
        }
        return;
    }
    
    // 正常显示逻辑
    elements.liveEmotionIcon.textContent = emotionIcons[data.emotion] || '😊';
    elements.liveEmotionText.textContent = data.emotion_cn || getEmotionChineseName(data.emotion);
    elements.liveEmotionText.style.color = ''; // 恢复默认颜色
    
    // 保存当前分析结果
    if (data.success) {
        currentAnalysisResult = {
            emotion: data.emotion,
            confidence: data.confidence
        };
        
        // 显示设为今日心情按钮（只在登录时显示）
        if (accessToken) {
            elements.setDailyMoodBtn.style.display = 'block';
        } else {
            elements.setDailyMoodBtn.style.display = 'none';
        }
    } else {
        currentAnalysisResult = null;
        elements.setDailyMoodBtn.style.display = 'none';
    }
    
    // 恢复图表容器（如果之前被替换成了文字）
    const chartContainer = document.querySelector('.result-chart-mini');
    if (chartContainer && (chartContainer.querySelector('.low-volume-msg') || !chartContainer.querySelector('canvas'))) {
        chartContainer.innerHTML = '<canvas id="liveResultChart"></canvas>';
        // 重新获取 canvas 引用，因为 innerHTML 改变了 DOM
        elements.liveResultChart = document.getElementById('liveResultChart');
    }
    
    // 显示语录
    const liveQuoteElement = document.getElementById('liveEmotionQuote');
    const liveQuoteTextElement = document.getElementById('liveEmotionQuoteText');
    if (data.quote && liveQuoteElement && liveQuoteTextElement) {
        liveQuoteTextElement.textContent = data.quote;
        liveQuoteElement.style.display = 'block';
    } else if (liveQuoteElement) {
        liveQuoteElement.style.display = 'none';
    }
    
    // 设置置信度条
    const confidence = data.confidence || 0;
    const confidencePercent = (confidence * 100).toFixed(1) + '%';
    elements.liveConfidenceBar.style.width = confidencePercent;
    elements.liveConfidenceText.textContent = confidencePercent;
    
    // 渲染迷你图表
    if (data.probabilities) {
        renderLiveChart(data.probabilities);
    }
}

// 渲染随心言专用迷你图表
function renderLiveChart(probabilities) {
    console.log("[DEBUG] renderLiveChart 被调用", probabilities);
    
    // 确保我们有正确的 canvas 元素
    const canvas = document.getElementById('liveResultChart');
    if (!canvas) {
        console.error("[ERROR] 找不到 liveResultChart canvas");
        return;
    }
    
    const ctx = canvas.getContext('2d');
    
    if (liveResultChart) {
        liveResultChart.destroy();
    }
    
    const labels = Object.keys(probabilities).map(key => getEmotionChineseName(key));
    const data = Object.values(probabilities);
    const colors = Object.keys(probabilities).map(key => emotionColors[key] || '#666');
    
    liveResultChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: colors.map(c => c + 'b3'), // 添加透明度
                borderColor: colors,
                borderWidth: 1,
                borderRadius: 4
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: (context) => `概率: ${(context.raw * 100).toFixed(1)}%`
                    }
                }
            },
            scales: {
                x: { 
                    beginAtZero: true,
                    max: 1,
                    ticks: {
                        display: false
                    },
                    grid: {
                        display: false
                    }
                },
                y: {
                    grid: { display: false },
                    ticks: { 
                        font: { size: 11 },
                        color: '#4a5568'
                    }
                }
            }
        }
    });
}

// 修改 analyzeFile 使其支持 File 对象直接分析
async function analyzeFile(file) {
    if (!file) return;
    
    console.log("[DEBUG] 开始分析文件:", file.name);
    showLoading(true);
    
    const formData = new FormData();
    formData.append('audio', file);
    formData.append('model', selectedModel); // 修复变量名：currentModel -> selectedModel
    
    try {
        const headers = {};
        if (accessToken) {
            headers['Authorization'] = `Bearer ${accessToken}`;
        }
        
        console.log("[DEBUG] 发送请求到 /api/predict");
        const response = await fetch(`${API_URL}/predict`, {
            method: 'POST',
            headers: headers,
            body: formData
        });
        
        console.log("[DEBUG] 收到响应:", response.status);
        
        // 无论成功失败，先关闭加载遮罩
        showLoading(false);
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.error || `HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        console.log("[DEBUG] 解析后的数据:", data);
        
        if (data.success || data.error_type === 'low_volume') {
            // 如果随心言模态框打开着，则在模态框内展示结果
            if (elements.liveModal.style.display === 'flex') {
                console.log("[DEBUG] 在随心言模态框展示结果");
                displayLiveResult(data);
            } else if (data.success) {
                console.log("[DEBUG] 在主界面展示结果");
                displayResults(data);
            }
            
            if (data.success) {
                showToast('分析成功', 'success');
                // 刷新历史记录
                loadHistory();
                loadProfile();
            } else {
                showToast(data.error, 'warning');
            }
        } else {
            showToast(data.error || '分析失败', 'error');
        }
    } catch (error) {
        console.error('[ERROR] 分析请求失败:', error);
        showToast(error.message || '请求失败，请检查服务器连接', 'error');
        showLoading(false); // 确保关闭加载遮罩
    }
}

// 显示加载状态
function showLoading(show) {
    elements.loadingOverlay.style.display = show ? 'flex' : 'none';
    elements.btnText.style.display = show ? 'none' : 'inline';
    elements.btnLoader.style.display = show ? 'inline' : 'none';
}

// 显示提示
function showToast(message, type = 'info') {
    elements.toast.textContent = message;
    elements.toast.className = `toast ${type} show`;
    
    setTimeout(() => {
        elements.toast.classList.remove('show');
    }, 3000);
}

// JobSeek Agent 主要JavaScript文件

// 全局变量
let currentSessionId = null;
let isConnected = false;

// 工具函数
const Utils = {
    // 生成随机ID
    generateId: function() {
        return 'id_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    },
    
    // 格式化时间
    formatTime: function(date) {
        return new Date(date).toLocaleString('zh-CN');
    },
    
    // 显示加载状态
    showLoading: function(element) {
        if (element) {
            element.innerHTML = '<div class="loading-spinner"></div> 加载中...';
        }
    },
    
    // 隐藏加载状态
    hideLoading: function(element, originalContent) {
        if (element && originalContent) {
            element.innerHTML = originalContent;
        }
    },
    
    // 显示通知
    showNotification: function(message, type = 'info') {
        const alertClass = `alert-${type}`;
        const alertHtml = `
            <div class="alert ${alertClass} alert-dismissible fade show" role="alert">
                ${message}
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            </div>
        `;
        
        // 创建通知容器（如果不存在）
        let notificationContainer = document.getElementById('notification-container');
        if (!notificationContainer) {
            notificationContainer = document.createElement('div');
            notificationContainer.id = 'notification-container';
            notificationContainer.style.cssText = `
                position: fixed;
                top: 20px;
                right: 20px;
                z-index: 9999;
                max-width: 400px;
            `;
            document.body.appendChild(notificationContainer);
        }
        
        // 添加通知
        const alertElement = document.createElement('div');
        alertElement.innerHTML = alertHtml;
        notificationContainer.appendChild(alertElement.firstElementChild);
        
        // 自动移除通知
        setTimeout(() => {
            const alert = notificationContainer.querySelector('.alert');
            if (alert) {
                alert.remove();
            }
        }, 5000);
    },
    
    // 防抖函数
    debounce: function(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    },
    
    // 节流函数
    throttle: function(func, limit) {
        let inThrottle;
        return function() {
            const args = arguments;
            const context = this;
            if (!inThrottle) {
                func.apply(context, args);
                inThrottle = true;
                setTimeout(() => inThrottle = false, limit);
            }
        };
    }
};

// API客户端
const API = {
    // 基础配置
    baseURL: '',
    
    // 发送请求
    request: async function(endpoint, options = {}) {
        const url = this.baseURL + endpoint;
        const defaultOptions = {
            headers: {
                'Content-Type': 'application/json',
            },
        };
        
        const finalOptions = { ...defaultOptions, ...options };
        
        try {
            const response = await fetch(url, finalOptions);
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            return await response.json();
        } catch (error) {
            console.error('API请求失败:', error);
            throw error;
        }
    },
    
    // 聊天API
    chat: async function(message, sessionId = null, userId = 1) {
        return this.request('/api/chat', {
            method: 'POST',
            body: JSON.stringify({
                message: message,
                session_id: sessionId,
                user_id: userId
            })
        });
    },
    
    // 职位搜索API
    searchJobs: async function(keyword, location = '', company = '', limit = 10) {
        return this.request('/api/jobs/search', {
            method: 'POST',
            body: JSON.stringify({
                keyword: keyword,
                location: location,
                company: company,
                limit: limit
            })
        });
    },
    
    // 获取职位统计API
    getJobStatistics: async function() {
        return this.request('/api/jobs/statistics', {
            method: 'GET'
        });
    },
    
    // 创建简历API
    createResume: async function(title, content, userId = 1) {
        return this.request('/api/resume/create', {
            method: 'POST',
            body: JSON.stringify({
                title: title,
                content: content,
                user_id: userId
            })
        });
    },
    
    // 获取简历列表API
    getResumes: async function(userId = 1) {
        return this.request(`/api/resume/list/${userId}`, {
            method: 'GET'
        });
    },
    
    // 获取会话信息API
    getSessionInfo: async function(sessionId) {
        return this.request(`/api/session/${sessionId}/info`, {
            method: 'GET'
        });
    },
    
    // 清理会话API
    clearSession: async function(sessionId) {
        return this.request(`/api/session/${sessionId}`, {
            method: 'DELETE'
        });
    }
};

// 聊天管理器
const ChatManager = {
    container: null,
    input: null,
    sessionId: null,
    messageCount: 0,
    
    // 初始化
    init: function(containerId, inputId) {
        this.container = document.getElementById(containerId);
        this.input = document.getElementById(inputId);
        this.sessionId = Utils.generateId();
        this.messageCount = 0;
        
        if (this.input) {
            this.bindEvents();
        }
    },
    
    // 绑定事件
    bindEvents: function() {
        // 输入框事件
        this.input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
        
        // 表单提交事件
        const form = this.input.closest('form');
        if (form) {
            form.addEventListener('submit', (e) => {
                e.preventDefault();
                this.sendMessage();
            });
        }
    },
    
    // 发送消息
    sendMessage: async function() {
        const message = this.input.value.trim();
        if (!message) return;
        
        // 添加用户消息
        this.addMessage(message, 'user');
        this.input.value = '';
        
        // 显示加载状态
        this.showTypingIndicator();
        
        try {
            // 发送到API
            const response = await API.chat(message, this.sessionId);
            
            // 隐藏加载状态
            this.hideTypingIndicator();
            
            if (response.status === 'success') {
                this.addMessage(response.response, 'assistant');
                this.sessionId = response.session_id;
            } else {
                this.addMessage('抱歉，处理您的请求时出现了错误。', 'assistant');
            }
        } catch (error) {
            this.hideTypingIndicator();
            this.addMessage('抱歉，网络连接出现问题，请稍后重试。', 'assistant');
            console.error('发送消息失败:', error);
        }
    },
    
    // 添加消息
    addMessage: function(content, sender) {
        if (!this.container) return;
        
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;
        
        const senderName = sender === 'user' ? '您' : 'JobSeek Agent';
        messageDiv.innerHTML = `<strong>${senderName}:</strong><br>${content}`;
        
        this.container.appendChild(messageDiv);
        this.scrollToBottom();
        
        this.messageCount++;
        this.updateMessageCount();
    },
    
    // 显示打字指示器
    showTypingIndicator: function() {
        const indicator = document.getElementById('typingIndicator');
        if (indicator) {
            indicator.style.display = 'block';
            this.scrollToBottom();
        }
    },
    
    // 隐藏打字指示器
    hideTypingIndicator: function() {
        const indicator = document.getElementById('typingIndicator');
        if (indicator) {
            indicator.style.display = 'none';
        }
    },
    
    // 滚动到底部
    scrollToBottom: function() {
        if (this.container) {
            this.container.scrollTop = this.container.scrollHeight;
        }
    },
    
    // 更新消息计数
    updateMessageCount: function() {
        const countElement = document.getElementById('messageCount');
        if (countElement) {
            countElement.textContent = this.messageCount;
        }
    },
    
    // 清理会话
    clearSession: async function() {
        if (confirm('确定要清理当前会话吗？这将清除所有对话历史。')) {
            try {
                await API.clearSession(this.sessionId);
                
                // 重新初始化
                this.sessionId = Utils.generateId();
                this.messageCount = 0;
                
                // 清空聊天记录
                if (this.container) {
                    this.container.innerHTML = '';
                }
                
                // 添加欢迎消息
                this.addMessage(`您好！我是您的智能求职助手。我可以帮助您：
                <ul class="mb-0 mt-2">
                    <li>搜索和分析职位信息</li>
                    <li>提供简历优化建议</li>
                    <li>生成求职信和跟进邮件</li>
                    <li>分析就业市场趋势</li>
                    <li>提供求职策略建议</li>
                </ul>
                <br>
                请告诉我您需要什么帮助？`, 'assistant');
                
                Utils.showNotification('会话已清理', 'success');
            } catch (error) {
                Utils.showNotification('清理会话失败', 'error');
                console.error('清理会话失败:', error);
            }
        }
    }
};

// 职位搜索管理器
const JobSearchManager = {
    // 搜索职位
    searchJobs: async function(keyword, location = '', company = '', limit = 10) {
        try {
            Utils.showNotification('正在搜索职位...', 'info');
            
            const response = await API.searchJobs(keyword, location, company, limit);
            
            if (response.jobs && response.jobs.length > 0) {
                this.displayJobs(response.jobs);
                Utils.showNotification(`找到 ${response.total} 个职位`, 'success');
            } else {
                this.displayNoResults();
                Utils.showNotification('未找到相关职位', 'warning');
            }
        } catch (error) {
            Utils.showNotification('搜索失败，请稍后重试', 'error');
            console.error('搜索职位失败:', error);
        }
    },
    
    // 显示职位列表
    displayJobs: function(jobs) {
        const container = document.getElementById('jobResults');
        if (!container) return;
        
        const jobsHtml = jobs.map(job => `
            <div class="card job-card mb-3">
                <div class="card-body">
                    <h5 class="job-title">${job.title}</h5>
                    <p class="job-company">
                        <i class="fas fa-building me-1"></i>${job.company}
                    </p>
                    <p class="job-location">
                        <i class="fas fa-map-marker-alt me-1"></i>${job.location}
                    </p>
                    ${job.salary ? `<p class="job-salary">
                        <i class="fas fa-money-bill-wave me-1"></i>${job.salary}
                    </p>` : ''}
                    <p class="card-text">${job.description.substring(0, 200)}...</p>
                    ${job.url ? `<a href="${job.url}" target="_blank" class="btn btn-primary btn-sm">
                        <i class="fas fa-external-link-alt me-1"></i>查看详情
                    </a>` : ''}
                </div>
            </div>
        `).join('');
        
        container.innerHTML = jobsHtml;
    },
    
    // 显示无结果
    displayNoResults: function() {
        const container = document.getElementById('jobResults');
        if (!container) return;
        
        container.innerHTML = `
            <div class="text-center py-5">
                <i class="fas fa-search fa-3x text-muted mb-3"></i>
                <h5 class="text-muted">未找到相关职位</h5>
                <p class="text-muted">请尝试调整搜索条件</p>
            </div>
        `;
    }
};

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    console.log('JobSeek Agent 初始化中...');
    
    // 初始化聊天管理器（如果不在聊天页面，聊天页面有自己的JavaScript）
    if (document.getElementById('chatContainer') && !window.location.pathname.includes('/chat')) {
        ChatManager.init('chatContainer', 'messageInput');
    }
    
    // 绑定全局事件
    bindGlobalEvents();
    
    console.log('JobSeek Agent 初始化完成');
});

// 绑定全局事件
function bindGlobalEvents() {
    // 清理会话按钮事件
    document.addEventListener('click', function(e) {
        if (e.target.closest('[onclick*="clearSession"]')) {
            e.preventDefault();
            ChatManager.clearSession();
        }
    });
    
    // 职位搜索表单事件（如果不在职位搜索页面，职位搜索页面有自己的JavaScript）
    if (!window.location.pathname.includes('/jobs')) {
        const jobSearchForm = document.getElementById('jobSearchForm');
        if (jobSearchForm) {
            jobSearchForm.addEventListener('submit', function(e) {
                e.preventDefault();
                
                const keyword = document.getElementById('searchKeyword').value;
                const location = document.getElementById('searchLocation').value;
                const company = document.getElementById('searchCompany').value;
                
                if (keyword.trim()) {
                    JobSearchManager.searchJobs(keyword, location, company);
                }
            });
        }
    }
} 
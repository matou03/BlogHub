// Global State
const API_BASE = '/api';
let currentUser = null;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initNavbar();
    initSearch();
    checkAuth();
});

// Auth Functions
function getToken() {
    return localStorage.getItem('access_token');
}

function setToken(token) {
    localStorage.setItem('access_token', token);
    document.cookie = `access_token=${token}; path=/; max-age=${60*60*24*7}`;
}

function removeToken() {
    localStorage.removeItem('access_token');
    document.cookie = 'access_token=; path=/; max-age=0';
}

async function checkAuth() {
    const token = getToken();
    if (!token) return null;
    
    try {
        const response = await fetchAPI('/users/me');
        currentUser = response;
        return response;
    } catch (error) {
        removeToken();
        return null;
    }
}

function logout() {
    removeToken();
    window.location.href = '/';
}

// API Helper
async function fetchAPI(endpoint, options = {}) {
    const token = getToken();
    const headers = {
        'Content-Type': 'application/json',
        ...options.headers
    };
    
    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }
    
    const response = await fetch(`${API_BASE}${endpoint}`, {
        ...options,
        headers
    });
    
    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Something went wrong');
    }
    
    return response.json();
}

// Navbar
function initNavbar() {
    const navToggle = document.getElementById('navToggle');
    const navMenu = document.querySelector('.nav-menu');
    const navAvatar = document.getElementById('navAvatar');
    const navDropdown = document.getElementById('navDropdown');
    
    if (navToggle && navMenu) {
        navToggle.addEventListener('click', () => {
            navMenu.classList.toggle('active');
        });
    }
    
    if (navAvatar && navDropdown) {
        navAvatar.addEventListener('click', (e) => {
            e.stopPropagation();
            navDropdown.classList.toggle('active');
        });
        
        document.addEventListener('click', () => {
            navDropdown.classList.remove('active');
        });
    }
}

// Search
function initSearch() {
    const searchInput = document.getElementById('searchInput');
    if (searchInput) {
        let timeout;
        searchInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter') {
                const query = searchInput.value.trim();
                if (query) {
                    window.location.href = `/?search=${encodeURIComponent(query)}`;
                }
            }
        });
    }
}

// Toast Notifications (Gemini Style)
function showToast(message, type = 'info') {
    const container = document.getElementById('toastContainer');
    if (!container) return;
    
    const colors = {
        success: 'bg-green-50 text-green-800 border-green-200',
        error: 'bg-red-50 text-red-800 border-red-200',
        warning: 'bg-yellow-50 text-yellow-800 border-yellow-200',
        info: 'bg-blue-50 text-blue-800 border-blue-200'
    };
    
    const icons = {
        success: '<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>',
        error: '<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>',
        warning: '<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"></path></svg>',
        info: '<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>'
    };
    
    const toast = document.createElement('div');
    toast.className = `flex items-center gap-3 px-4 py-3 rounded-2xl border shadow-lg ${colors[type]} animate-slide-in`;
    toast.innerHTML = `
        ${icons[type]}
        <span class="text-sm font-medium flex-1">${message}</span>
        <button class="hover:opacity-70 transition-opacity">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path></svg>
        </button>
    `;
    
    container.appendChild(toast);
    
    const closeBtn = toast.querySelector('button');
    closeBtn.addEventListener('click', () => {
        toast.remove();
    });
    
    setTimeout(() => {
        toast.remove();
    }, 5000);
}

// Date Formatting
function formatDate(dateString) {
    if (!dateString) return '';
    // Server returns UTC time without timezone suffix, add 'Z' to parse as UTC
    let normalizedDate = dateString;
    if (!dateString.endsWith('Z') && !dateString.includes('+')) {
        normalizedDate = dateString + 'Z';
    }
    const date = new Date(normalizedDate);
    const now = new Date();
    const diff = now - date;
    
    const minutes = Math.floor(diff / 60000);
    const hours = Math.floor(diff / 3600000);
    const days = Math.floor(diff / 86400000);
    
    if (minutes < 1) return '刚刚';
    if (minutes < 60) return `${minutes}分钟前`;
    if (hours < 24) return `${hours}小时前`;
    if (days < 7) return `${days}天前`;
    
    return date.toLocaleDateString('zh-CN', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
}

// Create Blog Card HTML (Gemini Style)
function createBlogCard(blog) {
    const coverImage = blog.cover_image || '';
    const coverHtml = coverImage 
        ? `<div class="h-48 rounded-t-[1.5rem] bg-cover bg-center" style="background-image: url('${coverImage}');"></div>`
        : `<div class="h-48 rounded-t-[1.5rem] bg-gradient-to-br from-gemini-accent to-gemini-selected flex items-center justify-center">
               <svg class="w-12 h-12 text-gemini-accent-dark/30" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                   <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M19 20H5a2 2 0 01-2-2V6a2 2 0 012-2h10a2 2 0 012 2v1m2 13a2 2 0 01-2-2V7m2 13a2 2 0 002-2V9a2 2 0 00-2-2h-2m-4-3H9M7 16h6M7 8h6v4H7V8z"></path>
               </svg>
           </div>`;
    
    return `
        <article class="bg-white rounded-[1.5rem] overflow-hidden shadow-sm hover:shadow-md hover:-translate-y-1 transition-all duration-200 cursor-pointer flex flex-col" onclick="window.location.href='/blog/${blog.id}'">
            ${coverHtml}
            <div class="p-5 flex flex-col flex-1">
                <h2 class="text-lg font-semibold text-gemini-text mb-2 line-clamp-2">${escapeHtml(blog.title)}</h2>
                <p class="text-sm text-gemini-text-secondary mb-3 line-clamp-2">${escapeHtml(blog.summary || '')}</p>
                ${blog.tags && blog.tags.length > 0 ? `
                    <div class="flex flex-wrap gap-1.5 mb-3">
                        ${blog.tags.map(tag => `<span class="px-2 py-0.5 rounded-full text-xs font-medium bg-gemini-accent/50 text-gemini-accent-dark">${escapeHtml(tag.name)}</span>`).join('')}
                    </div>
                ` : ''}
                <div class="flex items-center justify-between mt-auto">
                    <div class="flex items-center gap-2">
                        <img src="${blog.author.avatar}" alt="${escapeHtml(blog.author.username)}" class="w-7 h-7 rounded-full object-cover">
                        <span class="text-sm text-gemini-text-secondary">${escapeHtml(blog.author.username)}</span>
                    </div>
                    <div class="flex items-center gap-3 text-xs text-gemini-text-secondary/70">
                        <span class="flex items-center gap-1"><svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"></path><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"></path></svg>${blog.view_count}</span>
                        <span class="flex items-center gap-1"><svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z"></path></svg>${blog.like_count}</span>
                        <span class="flex items-center gap-1"><svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z"></path></svg>${blog.comment_count}</span>
                    </div>
                </div>
            </div>
        </article>
    `;
}

// Create Blog Manage Card HTML (Gemini Style)
function createBlogManageCard(blog) {
    const coverImage = blog.cover_image || '';
    const coverHtml = coverImage 
        ? `<div class="w-24 h-24 rounded-2xl bg-cover bg-center flex-shrink-0" style="background-image: url('${coverImage}');"></div>`
        : `<div class="w-24 h-24 rounded-2xl bg-gradient-to-br from-gemini-accent to-gemini-selected flex items-center justify-center flex-shrink-0">
               <svg class="w-8 h-8 text-gemini-accent-dark/30" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                   <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M19 20H5a2 2 0 01-2-2V6a2 2 0 012-2h10a2 2 0 012 2v1m2 13a2 2 0 01-2-2V7m2 13a2 2 0 002-2V9a2 2 0 00-2-2h-2m-4-3H9M7 16h6M7 8h6v4H7V8z"></path>
               </svg>
           </div>`;
    
    return `
        <div class="bg-white rounded-[1.5rem] p-4 shadow-sm hover:shadow-md transition-all flex gap-4 items-center">
            ${coverHtml}
            <div class="flex-1 min-w-0">
                <h3 class="text-base font-semibold text-gemini-text mb-1 truncate">${escapeHtml(blog.title)}</h3>
                <div class="flex flex-wrap gap-x-4 gap-y-1 text-xs text-gemini-text-secondary mb-2">
                    <span class="flex items-center gap-1"><svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z"></path></svg>${formatDate(blog.created_at)}</span>
                    <span class="flex items-center gap-1"><svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"></path><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"></path></svg>${blog.view_count}</span>
                    <span class="flex items-center gap-1"><svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z"></path></svg>${blog.like_count}</span>
                    <span class="flex items-center gap-1"><svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z"></path></svg>${blog.comment_count}</span>
                </div>
                <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${blog.is_published ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-600'}">
                    ${blog.is_published ? '已发布' : '草稿'}
                </span>
            </div>
            <div class="flex items-center gap-2 flex-shrink-0">
                <a href="/blog/${blog.id}" class="w-9 h-9 rounded-full flex items-center justify-center text-gemini-text-secondary hover:bg-gemini-hover transition-colors">
                    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"></path><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"></path></svg>
                </a>
                <a href="/blog/${blog.id}/edit" class="w-9 h-9 rounded-full flex items-center justify-center text-gemini-text-secondary hover:bg-gemini-hover transition-colors">
                    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"></path></svg>
                </a>
                <button onclick="deleteBlog(${blog.id}, event)" class="w-9 h-9 rounded-full flex items-center justify-center text-red-500 hover:bg-red-50 transition-colors">
                    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"></path></svg>
                </button>
            </div>
        </div>
    `;
}

// Create Comment HTML (Gemini Style)
function createCommentHTML(comment, blogId) {
    const isOwner = currentUser && currentUser.id === comment.author.id;
    let repliesHTML = '';
    
    if (comment.replies && comment.replies.length > 0) {
        repliesHTML = `
            <div class="ml-12 mt-4 space-y-4 border-l-2 border-gray-100 pl-4">
                ${comment.replies.map(reply => createCommentHTML(reply, blogId)).join('')}
            </div>
        `;
    }
    
    return `
        <div class="py-4" data-comment-id="${comment.id}">
            <div class="flex gap-3">
                <img src="${comment.author.avatar}" alt="${escapeHtml(comment.author.username)}" class="w-10 h-10 rounded-full object-cover flex-shrink-0">
                <div class="flex-1 min-w-0">
                    <div class="flex items-center gap-2 mb-1">
                        <span class="font-medium text-gemini-text text-sm">${escapeHtml(comment.author.username)}</span>
                        <span class="text-xs text-gemini-text-secondary/60">${formatDate(comment.created_at)}</span>
                    </div>
                    <p class="text-sm text-gemini-text-secondary leading-relaxed mb-2">${escapeHtml(comment.content)}</p>
                    <div class="flex items-center gap-4">
                        <button onclick="replyToComment(${comment.id}, '${escapeHtml(comment.author.username)}')" class="flex items-center gap-1.5 text-xs text-gemini-text-secondary hover:text-gemini-accent-dark transition-colors">
                            <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 10h10a8 8 0 018 8v2M3 10l6 6m-6-6l6-6"></path></svg>
                            回复
                        </button>
                        ${isOwner ? `
                            <button onclick="deleteComment(${comment.id})" class="flex items-center gap-1.5 text-xs text-red-400 hover:text-red-600 transition-colors">
                                <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"></path></svg>
                                删除
                            </button>
                        ` : ''}
                    </div>
                </div>
            </div>
            ${repliesHTML}
        </div>
    `;
}

// Escape HTML
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Loading States (Gemini Style)
function showLoading(container) {
    container.innerHTML = `
        <div class="col-span-full flex justify-center py-12">
            <div class="w-8 h-8 border-4 border-gemini-accent border-t-transparent rounded-full animate-spin"></div>
        </div>
    `;
}

function showEmpty(container, message = '暂无内容', icon = 'inbox') {
    container.innerHTML = `
        <div class="col-span-full flex flex-col items-center justify-center py-16 text-center">
            <div class="w-16 h-16 rounded-full bg-gemini-accent/30 flex items-center justify-center mb-4">
                <svg class="w-8 h-8 text-gemini-accent-dark/50" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M20 13V6a2 2 0 00-2-2H6a2 2 0 00-2 2v7m16 0v5a2 2 0 01-2 2H6a2 2 0 01-2-2v-5m16 0h-2.586a1 1 0 00-.707.293l-2.414 2.414a1 1 0 01-.707.293h-3.172a1 1 0 01-.707-.293l-2.414-2.414A1 1 0 006.586 13H4"></path>
                </svg>
            </div>
            <h3 class="text-lg font-medium text-gemini-text mb-1">${message}</h3>
            <p class="text-sm text-gemini-text-secondary">暂时没有找到相关内容</p>
        </div>
    `;
}

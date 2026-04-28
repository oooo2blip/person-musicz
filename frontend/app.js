const { createApp, ref, computed, onMounted, watch, nextTick } = Vue;

const API_BASE_URL = 'http://localhost:8000/api';
const AUTH_TOKEN_KEY = 'music_collection_token';
const USER_KEY = 'music_collection_user';

const demoMusicListData = [
    {
        id: 1,
        title: 'Bohemian Rhapsody',
        artist: 'Queen',
        album: 'A Night at the Opera',
        cover_url: null,
        rating: 5,
        tags: ['摇滚', '经典'],
        created_at: '2024-01-15T10:30:00',
        play_count: 42,
        favorite: true,
        comment: '经典中的经典，百听不厌'
    },
    {
        id: 2,
        title: 'Take Five',
        artist: 'Dave Brubeck',
        album: 'Time Out',
        cover_url: null,
        rating: 4,
        tags: ['爵士', '经典'],
        created_at: '2024-01-16T14:20:00',
        play_count: 28,
        favorite: false,
        comment: null
    },
    {
        id: 3,
        title: '月光',
        artist: '贝多芬',
        album: '第十四钢琴奏鸣曲',
        cover_url: null,
        rating: 5,
        tags: ['古典'],
        created_at: '2024-01-17T09:15:00',
        play_count: 15,
        favorite: true,
        comment: '宁静的夜晚，优美的旋律'
    },
    {
        id: 4,
        title: 'Shape of You',
        artist: 'Ed Sheeran',
        album: '÷ (Divide)',
        cover_url: null,
        rating: 4,
        tags: ['流行', '电子'],
        created_at: '2024-01-18T16:45:00',
        play_count: 56,
        favorite: false,
        comment: null
    },
    {
        id: 5,
        title: 'Hotel California',
        artist: 'Eagles',
        album: 'Hotel California',
        cover_url: null,
        rating: 5,
        tags: ['摇滚', '经典', '民谣'],
        created_at: '2024-01-19T11:00:00',
        play_count: 35,
        favorite: true,
        comment: '吉他solo太精彩了'
    },
    {
        id: 6,
        title: 'So What',
        artist: 'Miles Davis',
        album: 'Kind of Blue',
        cover_url: null,
        rating: 5,
        tags: ['爵士'],
        created_at: '2024-01-20T13:30:00',
        play_count: 22,
        favorite: false,
        comment: null
    },
    {
        id: 7,
        title: '命运交响曲',
        artist: '贝多芬',
        album: '第五交响曲',
        cover_url: null,
        rating: 5,
        tags: ['古典'],
        created_at: '2024-01-21T08:00:00',
        play_count: 18,
        favorite: true,
        comment: '激昂澎湃，充满力量'
    },
    {
        id: 8,
        title: 'Blinding Lights',
        artist: 'The Weeknd',
        album: 'After Hours',
        cover_url: null,
        rating: 4,
        tags: ['流行', '电子'],
        created_at: '2024-01-22T17:20:00',
        play_count: 48,
        favorite: false,
        comment: null
    },
    {
        id: 9,
        title: 'Stairway to Heaven',
        artist: 'Led Zeppelin',
        album: 'Led Zeppelin IV',
        cover_url: null,
        rating: 5,
        tags: ['摇滚', '金属'],
        created_at: '2024-01-23T15:45:00',
        play_count: 30,
        favorite: true,
        comment: '摇滚史诗级作品'
    },
    {
        id: 10,
        title: 'Fly Me to the Moon',
        artist: 'Frank Sinatra',
        album: 'It Might as Well Be Swing',
        cover_url: null,
        rating: 4,
        tags: ['爵士', '经典'],
        created_at: '2024-01-24T12:00:00',
        play_count: 25,
        favorite: false,
        comment: null
    },
    {
        id: 11,
        title: '小步舞曲',
        artist: '巴赫',
        album: '管弦乐组曲',
        cover_url: null,
        rating: 4,
        tags: ['古典', '轻音乐'],
        created_at: '2024-01-25T10:30:00',
        play_count: 12,
        favorite: false,
        comment: null
    },
    {
        id: 12,
        title: 'Uptown Funk',
        artist: 'Bruno Mars',
        album: 'Uptown Special',
        cover_url: null,
        rating: 5,
        tags: ['流行', 'R&B'],
        created_at: '2024-01-26T14:15:00',
        play_count: 60,
        favorite: true,
        comment: '太有节奏感了'
    }
];

const calculateDemoStats = () => {
    const total_count = demoMusicListData.length;
    
    let ratedCount = 0;
    let totalRating = 0;
    let favoriteCount = 0;
    demoMusicListData.forEach(music => {
        if (music.rating) {
            ratedCount++;
            totalRating += music.rating;
        }
        if (music.favorite) {
            favoriteCount++;
        }
    });
    const average_rating = ratedCount > 0 ? Math.round((totalRating / ratedCount) * 100) / 100 : 0;
    
    const tagCounts = {};
    demoMusicListData.forEach(music => {
        if (music.tags && music.tags.length > 0) {
            music.tags.forEach(tag => {
                if (tag) {
                    tagCounts[tag] = (tagCounts[tag] || 0) + 1;
                }
            });
        }
    });
    
    const top_tags = Object.entries(tagCounts)
        .sort((a, b) => b[1] - a[1])
        .slice(0, 3)
        .map(([tag, count]) => ({ tag, count }));
    
    return {
        total_count,
        favorite_count: favoriteCount,
        average_rating,
        top_tags
    };
};

const chartColors = [
    'rgba(102, 126, 234, 0.8)',
    'rgba(118, 75, 162, 0.8)',
    'rgba(76, 175, 80, 0.8)',
    'rgba(255, 152, 0, 0.8)',
    'rgba(233, 30, 99, 0.8)',
    'rgba(0, 188, 212, 0.8)',
    'rgba(156, 39, 176, 0.8)',
    'rgba(255, 193, 7, 0.8)',
    'rgba(33, 150, 243, 0.8)',
    'rgba(139, 195, 74, 0.8)'
];

const chartBorderColors = [
    'rgba(102, 126, 234, 1)',
    'rgba(118, 75, 162, 1)',
    'rgba(76, 175, 80, 1)',
    'rgba(255, 152, 0, 1)',
    'rgba(233, 30, 99, 1)',
    'rgba(0, 188, 212, 1)',
    'rgba(156, 39, 176, 1)',
    'rgba(255, 193, 7, 1)',
    'rgba(33, 150, 243, 1)',
    'rgba(139, 195, 74, 1)'
];

const app = createApp({
    setup() {
        const isLoggedIn = ref(false);
        const currentUser = ref(null);
        const authMode = ref('login');
        const showAuthModal = ref(false);
        const authForm = ref({
            username: '',
            password: ''
        });
        const authLoading = ref(false);
        
        const currentView = ref('list');
        const musicList = ref([]);
        const loading = ref(false);
        const searchKeyword = ref('');
        
        const sortBy = ref(null);
        const sortOrder = ref('desc');
        
        const showFilterPanel = ref(false);
        const filterParams = ref({
            tags: [],
            minRating: null,
            maxRating: null,
            favorite: null,
            startDate: '',
            endDate: ''
        });
        
        const pagination = ref(null);
        const pageSize = ref(20);
        
        const stats = ref({
            total_count: 0,
            favorite_count: 0,
            average_rating: 0,
            top_tags: []
        });
        
        const analytics = ref({
            total_music: 0,
            total_favorites: 0,
            avg_rating: 0,
            tag_stats: [],
            rating_distribution: [],
            monthly_trend: [],
            play_top10: []
        });
        const analyticsLoading = ref(false);
        
        const allTags = ref([]);
        
        const demoMusicList = ref(demoMusicListData);
        const demoStats = ref(calculateDemoStats());
        const demoSearchKeyword = ref('');
        
        const showModal = ref(false);
        const isEdit = ref(false);
        const editingMusicId = ref(null);
        const formData = ref({
            title: '',
            artist: '',
            album: '',
            cover_url: '',
            rating: null,
            tags: [],
            comment: ''
        });
        
        const availableTags = ref(['摇滚', '爵士', '古典', '流行', '电子', '民谣', '嘻哈', 'R&B', '轻音乐', '金属']);
        const showCustomTag = ref(false);
        const customTagInput = ref('');
        
        const hoveredMusicId = ref(null);
        
        const showImportModal = ref(false);
        const importMode = ref('merge');
        const selectedFile = ref(null);
        const importLoading = ref(false);
        const fileInput = ref(null);
        
        const showDeleteModal = ref(false);
        const deletingMusic = ref(null);
        
        const toast = ref({
            show: false,
            message: '',
            type: 'success'
        });
        
        const tagChartRef = ref(null);
        const ratingChartRef = ref(null);
        const trendChartRef = ref(null);
        
        let tagChartInstance = null;
        let ratingChartInstance = null;
        let trendChartInstance = null;
        
        const defaultCover = 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjAwIiBoZWlnaHQ9IjIwMCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMjAwIiBoZWlnaHQ9IjIwMCIgZmlsbD0iI2U5ZTllOSIvPjx0ZXh0IHg9IjEwMCIgeT0iMTEwIiBmb250LWZhbWlseT0iQXJpYWwiIGZvbnQtc2l6ZT0iNTAiIGZpbGw9IiM5OTkiIHRleHQtYW5jaG9yPSJtaWRkbGUiPuW8gTwvdGV4dD48L3N2Zz4=';
        
        const getAuthHeaders = () => {
            const token = localStorage.getItem(AUTH_TOKEN_KEY);
            if (token) {
                return {
                    'Authorization': `Bearer ${token}`,
                    'Content-Type': 'application/json'
                };
            }
            return {
                'Content-Type': 'application/json'
            };
        };
        
        const showToast = (message, type = 'success') => {
            toast.value = {
                show: true,
                message,
                type
            };
            setTimeout(() => {
                toast.value.show = false;
            }, 3000);
        };
        
        const checkAuth = () => {
            const token = localStorage.getItem(AUTH_TOKEN_KEY);
            const userStr = localStorage.getItem(USER_KEY);
            if (token && userStr) {
                try {
                    currentUser.value = JSON.parse(userStr);
                    isLoggedIn.value = true;
                    return true;
                } catch (e) {
                    localStorage.removeItem(AUTH_TOKEN_KEY);
                    localStorage.removeItem(USER_KEY);
                }
            }
            isLoggedIn.value = false;
            return false;
        };
        
        const openAuthModal = (mode) => {
            authMode.value = mode;
            authForm.value = { username: '', password: '' };
            showAuthModal.value = true;
        };
        
        const closeAuthModal = () => {
            showAuthModal.value = false;
            authForm.value = { username: '', password: '' };
        };
        
        const handleLogin = async () => {
            if (!authForm.value.username || !authForm.value.password) {
                showToast('请输入用户名和密码', 'error');
                return;
            }
            
            authLoading.value = true;
            try {
                const response = await fetch(`${API_BASE_URL}/auth/login`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        username: authForm.value.username,
                        password: authForm.value.password
                    })
                });
                
                if (response.ok) {
                    const data = await response.json();
                    localStorage.setItem(AUTH_TOKEN_KEY, data.access_token);
                    
                    const userResponse = await fetch(`${API_BASE_URL}/auth/me`, {
                        headers: getAuthHeaders()
                    });
                    if (userResponse.ok) {
                        const userData = await userResponse.json();
                        localStorage.setItem(USER_KEY, JSON.stringify(userData));
                        currentUser.value = userData;
                    }
                    
                    isLoggedIn.value = true;
                    showToast('登录成功', 'success');
                    closeAuthModal();
                    fetchAllData();
                } else {
                    const errorData = await response.json();
                    showToast(errorData.detail || '登录失败', 'error');
                }
            } catch (error) {
                console.error('Login error:', error);
                showToast('登录失败，请检查网络连接', 'error');
            } finally {
                authLoading.value = false;
            }
        };
        
        const handleRegister = async () => {
            if (!authForm.value.username || !authForm.value.password) {
                showToast('请输入用户名和密码', 'error');
                return;
            }
            
            authLoading.value = true;
            try {
                const response = await fetch(`${API_BASE_URL}/auth/register`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        username: authForm.value.username,
                        password: authForm.value.password
                    })
                });
                
                if (response.ok) {
                    showToast('注册成功，请登录', 'success');
                    authMode.value = 'login';
                    authForm.value.password = '';
                } else {
                    const errorData = await response.json();
                    showToast(errorData.detail || '注册失败', 'error');
                }
            } catch (error) {
                console.error('Register error:', error);
                showToast('注册失败，请检查网络连接', 'error');
            } finally {
                authLoading.value = false;
            }
        };
        
        const handleLogout = () => {
            localStorage.removeItem(AUTH_TOKEN_KEY);
            localStorage.removeItem(USER_KEY);
            isLoggedIn.value = false;
            currentUser.value = null;
            musicList.value = [];
            stats.value = { total_count: 0, favorite_count: 0, average_rating: 0, top_tags: [] };
            pagination.value = null;
            allTags.value = [];
            showToast('已退出登录', 'success');
        };
        
        const fetchAllTags = async () => {
            if (!isLoggedIn.value) return;
            
            try {
                const response = await fetch(`${API_BASE_URL}/music/tags/all/`, {
                    headers: getAuthHeaders()
                });
                
                if (response.ok) {
                    allTags.value = await response.json();
                }
            } catch (error) {
                console.error('Error fetching tags:', error);
            }
        };
        
        const fetchMusicList = async (page = 1) => {
            if (!isLoggedIn.value) return;
            
            loading.value = true;
            try {
                let url = `${API_BASE_URL}/music/paginated/?page=${page}&page_size=${pageSize.value}`;
                const params = [];
                
                if (sortBy.value) {
                    params.push(`sort_by=${sortBy.value}`);
                    params.push(`sort_order=${sortOrder.value}`);
                }
                
                if (filterParams.value.tags && filterParams.value.tags.length > 0) {
                    filterParams.value.tags.forEach(tag => {
                        params.push(`tags=${encodeURIComponent(tag)}`);
                    });
                }
                
                if (filterParams.value.minRating !== null && filterParams.value.minRating !== '') {
                    params.push(`min_rating=${filterParams.value.minRating}`);
                }
                
                if (filterParams.value.maxRating !== null && filterParams.value.maxRating !== '') {
                    params.push(`max_rating=${filterParams.value.maxRating}`);
                }
                
                if (filterParams.value.favorite !== null) {
                    params.push(`favorite=${filterParams.value.favorite}`);
                }
                
                if (filterParams.value.startDate) {
                    params.push(`start_date=${filterParams.value.startDate}`);
                }
                
                if (filterParams.value.endDate) {
                    params.push(`end_date=${filterParams.value.endDate}`);
                }
                
                if (searchKeyword.value.trim()) {
                    params.push(`keyword=${encodeURIComponent(searchKeyword.value)}`);
                }
                
                if (params.length > 0) {
                    url += `&${params.join('&')}`;
                }
                
                const response = await fetch(url, {
                    headers: getAuthHeaders()
                });
                
                if (response.ok) {
                    const data = await response.json();
                    musicList.value = data.items;
                    pagination.value = {
                        total: data.total,
                        page: data.page,
                        page_size: data.page_size,
                        total_pages: data.total_pages
                    };
                } else if (response.status === 401) {
                    handleLogout();
                    showToast('登录已过期，请重新登录', 'error');
                }
            } catch (error) {
                console.error('Error fetching music list:', error);
                showToast('获取音乐列表失败', 'error');
            } finally {
                loading.value = false;
            }
        };
        
        const fetchStats = async () => {
            if (!isLoggedIn.value) return;
            
            try {
                const response = await fetch(`${API_BASE_URL}/music/stats/`, {
                    headers: getAuthHeaders()
                });
                
                if (response.ok) {
                    stats.value = await response.json();
                }
            } catch (error) {
                console.error('Error fetching stats:', error);
            }
        };
        
        const fetchAnalytics = async () => {
            if (!isLoggedIn.value) return;
            
            analyticsLoading.value = true;
            try {
                const response = await fetch(`${API_BASE_URL}/music/analytics/`, {
                    headers: getAuthHeaders()
                });
                
                if (response.ok) {
                    analytics.value = await response.json();
                    await nextTick();
                    renderCharts();
                }
            } catch (error) {
                console.error('Error fetching analytics:', error);
            } finally {
                analyticsLoading.value = false;
            }
        };
        
        const renderCharts = () => {
            if (tagChartInstance) {
                tagChartInstance.destroy();
            }
            if (tagChartRef.value && analytics.value.tag_stats && analytics.value.tag_stats.length > 0) {
                const ctx = tagChartRef.value.getContext('2d');
                tagChartInstance = new Chart(ctx, {
                    type: 'pie',
                    data: {
                        labels: analytics.value.tag_stats.map(t => t.name),
                        datasets: [{
                            data: analytics.value.tag_stats.map(t => t.count),
                            backgroundColor: analytics.value.tag_stats.map((_, i) => chartColors[i % chartColors.length]),
                            borderColor: analytics.value.tag_stats.map((_, i) => chartBorderColors[i % chartBorderColors.length]),
                            borderWidth: 2
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: true,
                        plugins: {
                            legend: {
                                position: 'bottom'
                            }
                        }
                    }
                });
            }
            
            if (ratingChartInstance) {
                ratingChartInstance.destroy();
            }
            if (ratingChartRef.value) {
                const ctx = ratingChartRef.value.getContext('2d');
                const ratingData = [];
                for (let i = 1; i <= 5; i++) {
                    const item = analytics.value.rating_distribution?.find(r => r.rating === i);
                    ratingData.push(item ? item.count : 0);
                }
                
                ratingChartInstance = new Chart(ctx, {
                    type: 'bar',
                    data: {
                        labels: ['1星', '2星', '3星', '4星', '5星'],
                        datasets: [{
                            label: '音乐数量',
                            data: ratingData,
                            backgroundColor: chartColors.slice(0, 5),
                            borderColor: chartBorderColors.slice(0, 5),
                            borderWidth: 2
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: true,
                        scales: {
                            y: {
                                beginAtZero: true,
                                ticks: {
                                    stepSize: 1
                                }
                            }
                        },
                        plugins: {
                            legend: {
                                display: false
                            }
                        }
                    }
                });
            }
            
            if (trendChartInstance) {
                trendChartInstance.destroy();
            }
            if (trendChartRef.value && analytics.value.monthly_trend && analytics.value.monthly_trend.length > 0) {
                const ctx = trendChartRef.value.getContext('2d');
                trendChartInstance = new Chart(ctx, {
                    type: 'line',
                    data: {
                        labels: analytics.value.monthly_trend.map(t => t.month),
                        datasets: [{
                            label: '添加数量',
                            data: analytics.value.monthly_trend.map(t => t.count),
                            fill: true,
                            backgroundColor: 'rgba(102, 126, 234, 0.2)',
                            borderColor: 'rgba(102, 126, 234, 1)',
                            borderWidth: 3,
                            tension: 0.4,
                            pointRadius: 5,
                            pointBackgroundColor: 'rgba(102, 126, 234, 1)',
                            pointBorderColor: '#fff',
                            pointBorderWidth: 2
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: true,
                        scales: {
                            y: {
                                beginAtZero: true,
                                ticks: {
                                    stepSize: 1
                                }
                            }
                        },
                        plugins: {
                            legend: {
                                display: false
                            }
                        }
                    }
                });
            }
        };
        
        const fetchAllData = () => {
            fetchMusicList();
            fetchStats();
            fetchAllTags();
        };
        
        const searchDemoMusic = () => {
        };
        
        const searchMusic = async () => {
            if (pagination.value) {
                pagination.value.page = 1;
            }
            await fetchMusicList(1);
        };
        
        const clearSearch = () => {
            searchKeyword.value = '';
            if (pagination.value) {
                pagination.value.page = 1;
            }
            fetchMusicList(1);
        };
        
        const toggleFilterPanel = () => {
            showFilterPanel.value = !showFilterPanel.value;
        };
        
        const toggleFilterTag = (tagName) => {
            const index = filterParams.value.tags.indexOf(tagName);
            if (index > -1) {
                filterParams.value.tags.splice(index, 1);
            } else {
                filterParams.value.tags.push(tagName);
            }
        };
        
        const hasActiveFilters = computed(() => {
            return filterParams.value.tags.length > 0 ||
                   filterParams.value.minRating !== null && filterParams.value.minRating !== '' ||
                   filterParams.value.maxRating !== null && filterParams.value.maxRating !== '' ||
                   filterParams.value.favorite !== null ||
                   filterParams.value.startDate ||
                   filterParams.value.endDate;
        });
        
        const applyFilters = async () => {
            if (pagination.value) {
                pagination.value.page = 1;
            }
            await fetchMusicList(1);
        };
        
        const clearFilters = () => {
            filterParams.value = {
                tags: [],
                minRating: null,
                maxRating: null,
                favorite: null,
                startDate: '',
                endDate: ''
            };
            if (pagination.value) {
                pagination.value.page = 1;
            }
            fetchMusicList(1);
        };
        
        const filterByTag = (tagName) => {
            filterParams.value.tags = [tagName];
            showFilterPanel.value = true;
            fetchMusicList(1);
        };
        
        const setSort = (field) => {
            if (sortBy.value === field) {
                sortOrder.value = sortOrder.value === 'asc' ? 'desc' : 'asc';
            } else {
                sortBy.value = field;
                sortOrder.value = 'desc';
            }
            
            fetchMusicList(pagination.value?.page || 1);
        };
        
        const visiblePages = computed(() => {
            if (!pagination.value || pagination.value.total_pages <= 1) {
                return [];
            }
            
            const pages = [];
            const current = pagination.value.page;
            const total = pagination.value.total_pages;
            const delta = 2;
            
            for (let i = 1; i <= total; i++) {
                if (i === 1 || i === total || (i >= current - delta && i <= current + delta)) {
                    if (pages.length > 0 && i - pages[pages.length - 1] > 1) {
                        pages.push('...');
                    }
                    pages.push(i);
                }
            }
            
            return pages;
        });
        
        const goToPage = (page) => {
            if (page >= 1 && page <= pagination.value.total_pages) {
                fetchMusicList(page);
            }
        };
        
        const playMusic = async (music) => {
            try {
                const response = await fetch(`${API_BASE_URL}/music/${music.id}/play`, {
                    method: 'POST',
                    headers: getAuthHeaders()
                });
                
                if (response.ok) {
                    const updatedMusic = await response.json();
                    const index = musicList.value.findIndex(m => m.id === music.id);
                    if (index > -1) {
                        musicList.value[index] = updatedMusic;
                    }
                    showToast(`正在播放：${music.title}`, 'success');
                }
            } catch (error) {
                console.error('Error playing music:', error);
                showToast('播放失败', 'error');
            }
        };
        
        const toggleFavorite = async (music) => {
            try {
                const response = await fetch(`${API_BASE_URL}/music/${music.id}/favorite`, {
                    method: 'POST',
                    headers: getAuthHeaders()
                });
                
                if (response.ok) {
                    const updatedMusic = await response.json();
                    const index = musicList.value.findIndex(m => m.id === music.id);
                    if (index > -1) {
                        musicList.value[index] = updatedMusic;
                    }
                    showToast(updatedMusic.favorite ? '已收藏' : '已取消收藏', 'success');
                    fetchStats();
                }
            } catch (error) {
                console.error('Error toggling favorite:', error);
                showToast('操作失败', 'error');
            }
        };
        
        const formValid = computed(() => {
            return formData.value.title.trim() !== '' && formData.value.artist.trim() !== '';
        });
        
        const openAddModal = () => {
            isEdit.value = false;
            editingMusicId.value = null;
            formData.value = {
                title: '',
                artist: '',
                album: '',
                cover_url: '',
                rating: null,
                tags: [],
                comment: ''
            };
            showCustomTag.value = false;
            customTagInput.value = '';
            showModal.value = true;
        };
        
        const openEditModal = (music) => {
            isEdit.value = true;
            editingMusicId.value = music.id;
            formData.value = {
                title: music.title,
                artist: music.artist,
                album: music.album || '',
                cover_url: music.cover_url || '',
                rating: music.rating || null,
                tags: music.tags || [],
                comment: music.comment || ''
            };
            showCustomTag.value = false;
            customTagInput.value = '';
            showModal.value = true;
        };
        
        const closeModal = () => {
            showModal.value = false;
            formData.value = {
                title: '',
                artist: '',
                album: '',
                cover_url: '',
                rating: null,
                tags: [],
                comment: ''
            };
        };
        
        const addCustomTag = () => {
            const tag = customTagInput.value.trim();
            if (tag && !formData.value.tags.includes(tag)) {
                formData.value.tags.push(tag);
                if (!availableTags.value.includes(tag)) {
                    availableTags.value.push(tag);
                }
            }
            customTagInput.value = '';
            showCustomTag.value = false;
        };
        
        const submitForm = async () => {
            if (!formValid.value) return;
            
            try {
                let response;
                const submitData = {
                    ...formData.value,
                    rating: formData.value.rating || null,
                    tags: formData.value.tags,
                    comment: formData.value.comment || null
                };
                
                if (isEdit.value) {
                    response = await fetch(`${API_BASE_URL}/music/${editingMusicId.value}`, {
                        method: 'PUT',
                        headers: getAuthHeaders(),
                        body: JSON.stringify(submitData)
                    });
                } else {
                    response = await fetch(`${API_BASE_URL}/music/`, {
                        method: 'POST',
                        headers: getAuthHeaders(),
                        body: JSON.stringify(submitData)
                    });
                }
                
                if (response.ok) {
                    showToast(isEdit.value ? '音乐更新成功' : '音乐添加成功', 'success');
                    closeModal();
                    fetchAllData();
                } else if (response.status === 401) {
                    handleLogout();
                    showToast('登录已过期，请重新登录', 'error');
                } else {
                    showToast(isEdit.value ? '更新失败' : '添加失败', 'error');
                }
            } catch (error) {
                console.error('Error submitting form:', error);
                showToast('操作失败', 'error');
            }
        };
        
        const confirmDelete = (music) => {
            deletingMusic.value = music;
            showDeleteModal.value = true;
        };
        
        const closeDeleteModal = () => {
            showDeleteModal.value = false;
            deletingMusic.value = null;
        };
        
        const deleteMusic = async () => {
            if (!deletingMusic.value) return;
            
            try {
                const response = await fetch(`${API_BASE_URL}/music/${deletingMusic.value.id}`, {
                    method: 'DELETE',
                    headers: getAuthHeaders()
                });
                
                if (response.ok) {
                    showToast('音乐删除成功', 'success');
                    closeDeleteModal();
                    fetchAllData();
                } else if (response.status === 401) {
                    handleLogout();
                    showToast('登录已过期，请重新登录', 'error');
                } else {
                    showToast('删除失败', 'error');
                }
            } catch (error) {
                console.error('Error deleting music:', error);
                showToast('删除失败', 'error');
            }
        };
        
        const handleExport = async () => {
            try {
                const response = await fetch(`${API_BASE_URL}/music/export/`, {
                    headers: getAuthHeaders()
                });
                
                if (response.ok) {
                    const data = await response.json();
                    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
                    const url = URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    a.href = url;
                    a.download = `music_collection_${new Date().toISOString().split('T')[0]}.json`;
                    document.body.appendChild(a);
                    a.click();
                    document.body.removeChild(a);
                    URL.revokeObjectURL(url);
                    showToast('导出成功', 'success');
                } else if (response.status === 401) {
                    handleLogout();
                    showToast('登录已过期，请重新登录', 'error');
                }
            } catch (error) {
                console.error('Export error:', error);
                showToast('导出失败', 'error');
            }
        };
        
        const closeImportModal = () => {
            showImportModal.value = false;
            selectedFile.value = null;
        };
        
        const triggerFileSelect = () => {
            if (fileInput.value) {
                fileInput.value.click();
            }
        };
        
        const handleFileSelect = (event) => {
            const files = event.target.files;
            if (files && files.length > 0) {
                selectedFile.value = files[0];
            }
        };
        
        const clearFileSelection = () => {
            selectedFile.value = null;
            if (fileInput.value) {
                fileInput.value.value = '';
            }
        };
        
        const formatFileSize = (bytes) => {
            if (bytes === 0) return '0 Bytes';
            const k = 1024;
            const sizes = ['Bytes', 'KB', 'MB', 'GB'];
            const i = Math.floor(Math.log(bytes) / Math.log(k));
            return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
        };
        
        const handleImport = async () => {
            if (!selectedFile.value) return;
            
            importLoading.value = true;
            try {
                const formData = new FormData();
                formData.append('file', selectedFile.value);
                
                const response = await fetch(`${API_BASE_URL}/music/import/?mode=${importMode.value}`, {
                    method: 'POST',
                    headers: {
                        'Authorization': getAuthHeaders()['Authorization']
                    },
                    body: formData
                });
                
                if (response.ok) {
                    const data = await response.json();
                    showToast(data.message || '导入成功', 'success');
                    closeImportModal();
                    fetchAllData();
                } else if (response.status === 401) {
                    handleLogout();
                    showToast('登录已过期，请重新登录', 'error');
                } else {
                    const errorData = await response.json();
                    showToast(errorData.detail || '导入失败', 'error');
                }
            } catch (error) {
                console.error('Import error:', error);
                showToast('导入失败', 'error');
            } finally {
                importLoading.value = false;
            }
        };
        
        watch(currentView, (newView) => {
            if (newView === 'analytics') {
                fetchAnalytics();
            }
        });
        
        onMounted(() => {
            if (checkAuth()) {
                fetchAllData();
            }
        });
        
        return {
            isLoggedIn,
            currentUser,
            authMode,
            showAuthModal,
            authForm,
            authLoading,
            openAuthModal,
            closeAuthModal,
            handleLogin,
            handleRegister,
            handleLogout,
            
            currentView,
            musicList,
            loading,
            searchKeyword,
            searchMusic,
            clearSearch,
            
            sortBy,
            sortOrder,
            setSort,
            
            showFilterPanel,
            filterParams,
            hasActiveFilters,
            toggleFilterPanel,
            toggleFilterTag,
            applyFilters,
            clearFilters,
            filterByTag,
            allTags,
            
            pagination,
            visiblePages,
            goToPage,
            
            stats,
            
            analytics,
            analyticsLoading,
            
            demoMusicList,
            demoStats,
            demoSearchKeyword,
            searchDemoMusic,
            
            showModal,
            isEdit,
            formData,
            formValid,
            availableTags,
            showCustomTag,
            customTagInput,
            openAddModal,
            openEditModal,
            closeModal,
            addCustomTag,
            submitForm,
            
            hoveredMusicId,
            
            showImportModal,
            importMode,
            selectedFile,
            importLoading,
            fileInput,
            closeImportModal,
            triggerFileSelect,
            handleFileSelect,
            clearFileSelection,
            formatFileSize,
            handleImport,
            
            showDeleteModal,
            deletingMusic,
            confirmDelete,
            closeDeleteModal,
            deleteMusic,
            
            playMusic,
            toggleFavorite,
            
            handleExport,
            
            toast,
            defaultCover,
            
            tagChartRef,
            ratingChartRef,
            trendChartRef
        };
    }
});

app.mount('#app');

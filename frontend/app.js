const { createApp, ref, computed, onMounted } = Vue;

const API_BASE_URL = 'http://localhost:8000/api/music';

const app = createApp({
    setup() {
        const musicList = ref([]);
        const loading = ref(false);
        const searchKeyword = ref('');
        
        const showModal = ref(false);
        const isEdit = ref(false);
        const editingMusicId = ref(null);
        const formData = ref({
            title: '',
            artist: '',
            album: '',
            cover_url: ''
        });
        
        const showDeleteModal = ref(false);
        const deletingMusic = ref(null);
        
        const toast = ref({
            show: false,
            message: '',
            type: 'success'
        });
        
        const defaultCover = 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjAwIiBoZWlnaHQ9IjIwMCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMjAwIiBoZWlnaHQ9IjIwMCIgZmlsbD0iI2U5ZTllOSIvPjx0ZXh0IHg9IjEwMCIgeT0iMTEwIiBmb250LWZhbWlseT0iQXJpYWwiIGZvbnQtc2l6ZT0iNTAiIGZpbGw9IiM5OTkiIHRleHQtYW5jaG9yPSJtaWRkbGUiPuW8gTwvdGV4dD48L3N2Zz4=';
        
        const formValid = computed(() => {
            return formData.value.title.trim() !== '' && formData.value.artist.trim() !== '';
        });
        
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
        
        const fetchMusicList = async () => {
            loading.value = true;
            try {
                const response = await fetch(API_BASE_URL + '/');
                if (response.ok) {
                    musicList.value = await response.json();
                }
            } catch (error) {
                console.error('Error fetching music list:', error);
                showToast('获取音乐列表失败', 'error');
            } finally {
                loading.value = false;
            }
        };
        
        const searchMusic = async () => {
            if (!searchKeyword.value.trim()) {
                fetchMusicList();
                return;
            }
            
            loading.value = true;
            try {
                const response = await fetch(`${API_BASE_URL}/search/?keyword=${encodeURIComponent(searchKeyword.value)}`);
                if (response.ok) {
                    musicList.value = await response.json();
                }
            } catch (error) {
                console.error('Error searching music:', error);
                showToast('搜索失败', 'error');
            } finally {
                loading.value = false;
            }
        };
        
        const clearSearch = () => {
            searchKeyword.value = '';
            fetchMusicList();
        };
        
        const openAddModal = () => {
            isEdit.value = false;
            editingMusicId.value = null;
            formData.value = {
                title: '',
                artist: '',
                album: '',
                cover_url: ''
            };
            showModal.value = true;
        };
        
        const openEditModal = (music) => {
            isEdit.value = true;
            editingMusicId.value = music.id;
            formData.value = {
                title: music.title,
                artist: music.artist,
                album: music.album || '',
                cover_url: music.cover_url || ''
            };
            showModal.value = true;
        };
        
        const closeModal = () => {
            showModal.value = false;
            formData.value = {
                title: '',
                artist: '',
                album: '',
                cover_url: ''
            };
        };
        
        const submitForm = async () => {
            if (!formValid.value) return;
            
            try {
                let response;
                if (isEdit.value) {
                    response = await fetch(`${API_BASE_URL}/${editingMusicId.value}`, {
                        method: 'PUT',
                        headers: {
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify(formData.value)
                    });
                } else {
                    response = await fetch(API_BASE_URL + '/', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify(formData.value)
                    });
                }
                
                if (response.ok) {
                    showToast(isEdit.value ? '音乐更新成功' : '音乐添加成功', 'success');
                    closeModal();
                    fetchMusicList();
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
                const response = await fetch(`${API_BASE_URL}/${deletingMusic.value.id}`, {
                    method: 'DELETE'
                });
                
                if (response.ok) {
                    showToast('音乐删除成功', 'success');
                    closeDeleteModal();
                    fetchMusicList();
                } else {
                    showToast('删除失败', 'error');
                }
            } catch (error) {
                console.error('Error deleting music:', error);
                showToast('删除失败', 'error');
            }
        };
        
        onMounted(() => {
            fetchMusicList();
        });
        
        return {
            musicList,
            loading,
            searchKeyword,
            showModal,
            isEdit,
            formData,
            formValid,
            showDeleteModal,
            deletingMusic,
            toast,
            defaultCover,
            fetchMusicList,
            searchMusic,
            clearSearch,
            openAddModal,
            openEditModal,
            closeModal,
            submitForm,
            confirmDelete,
            closeDeleteModal,
            deleteMusic
        };
    }
});

app.mount('#app');

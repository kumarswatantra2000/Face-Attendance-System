let video = null;
let canvas = null;
let stream = null;
let capturedFaceData = null;

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

const csrftoken = getCookie('csrftoken');

document.addEventListener('DOMContentLoaded', function() {
    initLoginPage();
    initRegisterPage();
    initAttendancePage();
});

function initLoginPage() {
    const tabBtns = document.querySelectorAll('.tab-btn');
    const passwordForm = document.getElementById('password-form');
    const startCameraBtn = document.getElementById('start-camera');
    const captureFaceBtn = document.getElementById('capture-face');

    if (tabBtns.length) {
        tabBtns.forEach(btn => {
            btn.addEventListener('click', function() {
                tabBtns.forEach(b => b.classList.remove('active'));
                this.classList.add('active');
                
                const tab = this.dataset.tab;
                document.querySelectorAll('.tab-content').forEach(c => c.classList.add('hidden'));
                document.getElementById(`${tab}-tab`).classList.remove('hidden');
                
                if (tab === 'face') {
                    video = document.getElementById('video');
                    canvas = document.getElementById('canvas');
                }
            });
        });
    }

    if (passwordForm) {
        passwordForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            const username = document.getElementById('username').value;
            const password = document.getElementById('password').value;
            
            try {
                const response = await fetch('/login/', {
                    method: 'POST',
                    headers: { 
                        'Content-Type': 'application/json',
                        'X-CSRFToken': csrftoken
                    },
                    body: JSON.stringify({ login_type: 'password', username, password })
                });
                
                const data = await response.json();
                showMessage('message', data);
                
                if (data.success && data.redirect_url) {
                    setTimeout(() => window.location.href = data.redirect_url, 1000);
                }
            } catch (error) {
                showMessage('message', { success: false, message: 'Something went wrong' });
            }
        });
    }

    if (startCameraBtn) {
        startCameraBtn.addEventListener('click', startCameraLogin);
    }

    if (captureFaceBtn) {
        captureFaceBtn.addEventListener('click', loginWithFace);
    }
}

function initRegisterPage() {
    const registerForm = document.getElementById('register-form');
    const startCameraBtn = document.getElementById('start-camera-register');
    const captureFaceBtn = document.getElementById('capture-face-register');

    if (startCameraBtn) {
        startCameraBtn.addEventListener('click', startCameraRegister);
    }

    if (captureFaceBtn) {
        captureFaceBtn.addEventListener('click', captureFaceRegister);
    }

    if (registerForm) {
        registerForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const username = document.getElementById('reg-username').value;
            const email = document.getElementById('reg-email').value;
            const password = document.getElementById('reg-password').value;
            
            if (!capturedFaceData) {
                showMessage('message', { success: false, message: 'Please capture your face first' });
                return;
            }
            
            try {
                const response = await fetch('/register/', {
                    method: 'POST',
                    headers: { 
                        'Content-Type': 'application/json',
                        'X-CSRFToken': csrftoken
                    },
                    body: JSON.stringify({ username, email, password, face_data: capturedFaceData })
                });
                
                const data = await response.json();
                showMessage('message', data);
                
                if (data.success) {
                    setTimeout(() => window.location.href = '/login/', 1500);
                }
            } catch (error) {
                showMessage('message', { success: false, message: 'Something went wrong' });
            }
        });
    }
}

function initAttendancePage() {
    const startCameraBtn = document.getElementById('start-attendance-camera');
    const checkinBtn = document.getElementById('checkin-btn');
    const checkoutBtn = document.getElementById('checkout-btn');

    if (startCameraBtn) {
        startCameraBtn.addEventListener('click', startCameraAttendance);
    }

    if (checkinBtn) {
        checkinBtn.addEventListener('click', () => markAttendance('checkin'));
    }

    if (checkoutBtn) {
        checkoutBtn.addEventListener('click', () => markAttendance('checkout'));
    }
}

async function startCameraLogin() {
    try {
        stream = await navigator.mediaDevices.getUserMedia({ video: true });
        video.srcObject = stream;
        document.getElementById('start-camera').classList.add('hidden');
        document.getElementById('capture-face').classList.remove('hidden');
    } catch (error) {
        console.error('Camera error:', error);
    }
}

async function startCameraRegister() {
    video = document.getElementById('video-register');
    canvas = document.getElementById('canvas-register');
    
    try {
        stream = await navigator.mediaDevices.getUserMedia({ video: true });
        video.srcObject = stream;
        document.getElementById('start-camera-register').classList.add('hidden');
        document.getElementById('capture-face-register').classList.remove('hidden');
    } catch (error) {
        console.error('Camera error:', error);
    }
}

async function startCameraAttendance() {
    video = document.getElementById('attendance-video');
    canvas = document.getElementById('attendance-canvas');
    
    try {
        stream = await navigator.mediaDevices.getUserMedia({ video: true });
        video.srcObject = stream;
        document.getElementById('start-attendance-camera').classList.add('hidden');
        document.getElementById('checkin-btn').classList.remove('hidden');
        document.getElementById('checkout-btn').classList.remove('hidden');
    } catch (error) {
        console.error('Camera error:', error);
    }
}

function captureFaceRegister() {
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
    capturedFaceData = canvas.toDataURL('image/jpeg');
    document.getElementById('captured-preview').classList.remove('hidden');
}

async function loginWithFace() {
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
    const faceData = canvas.toDataURL('image/jpeg');
    
    try {
        const response = await fetch('/login/', {
            method: 'POST',
            headers: { 
                'Content-Type': 'application/json',
                'X-CSRFToken': csrftoken
            },
            body: JSON.stringify({ login_type: 'face', face_data: faceData })
        });
        
        const data = await response.json();
        showMessage('message', data);
        
        if (data.success && data.redirect_url) {
            setTimeout(() => window.location.href = data.redirect_url, 1000);
        }
    } catch (error) {
        showMessage('message', { success: false, message: 'Something went wrong' });
    }
}

async function markAttendance(action) {
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
    const faceData = canvas.toDataURL('image/jpeg');
    
    try {
        const response = await fetch('/attendance/', {
            method: 'POST',
            headers: { 
                'Content-Type': 'application/json',
                'X-CSRFToken': csrftoken
            },
            body: JSON.stringify({ action, face_data: faceData })
        });
        
        const data = await response.json();
        showMessage('attendance-message', data);
        
        if (data.success) {
            setTimeout(() => window.location.reload(), 1500);
        }
    } catch (error) {
        showMessage('attendance-message', { success: false, message: 'Something went wrong' });
    }
}

function showMessage(elementId, data) {
    const element = document.getElementById(elementId);
    if (element) {
        element.textContent = data.message;
        element.className = 'message ' + (data.success ? 'success' : 'error');
    }
}

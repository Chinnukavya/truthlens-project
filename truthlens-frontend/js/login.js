console.log('🔐 Login script loaded!');

window.addEventListener('load', function() {
    console.log('✅ Page loaded');
    
    const loginForm = document.getElementById('loginForm');
    const emailInput = document.getElementById('email');
    const passwordInput = document.getElementById('password');
    const rememberMe = document.getElementById('rememberMe');
    const togglePassword = document.getElementById('togglePassword');
    const demoLogin = document.getElementById('demoLogin');
    
    if (!loginForm) {
        console.error('❌ Form not found!');
        return;
    }
    
    console.log('✅ All elements found');
    
    const DEMO_USERS = {
        'demo@truthlens.com': {
            name: 'Demo User',
            password: 'demo123'
        },
        'admin@truthlens.com': {
            name: 'Admin User',
            password: 'admin123'
        },
        'user@truthlens.com': {
            name: 'Test User',
            password: 'user123'
        }
    };
    
    togglePassword.addEventListener('click', function(e) {
        e.preventDefault();
        const type = passwordInput.type === 'password' ? 'text' : 'password';
        passwordInput.type = type;
        
        const icon = this.querySelector('i');
        icon.classList.toggle('fa-eye');
        icon.classList.toggle('fa-eye-slash');
    });
    
    demoLogin.addEventListener('click', function(e) {
        e.preventDefault();
        console.log('🚀 Demo login clicked');
        
        emailInput.value = 'demo@truthlens.com';
        passwordInput.value = 'demo123';
        
        this.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Logging in...';
        this.disabled = true;
        
        setTimeout(function() {
            sessionStorage.setItem('loggedIn', 'true');
            sessionStorage.setItem('userEmail', 'demo@truthlens.com');
            sessionStorage.setItem('userName', 'Demo User');
            
            showMessage('Login successful!', 'success');
            
            setTimeout(function() {
                window.location.href = 'index.html';
            }, 1000);
        }, 800);
    });
    
    loginForm.addEventListener('submit', function(e) {
        e.preventDefault();
        console.log('📝 Form submitted');
        
        const email = emailInput.value.trim();
        const password = passwordInput.value;
        
        const allUsers = getAllUsers();
        
        if (allUsers[email] && allUsers[email].password === password) {
            console.log('✅ Login successful');
            
            const storage = rememberMe.checked ? localStorage : sessionStorage;
            storage.setItem('loggedIn', 'true');
            storage.setItem('userEmail', email);
            storage.setItem('userName', allUsers[email].name);
            
            showMessage('Login successful! Redirecting...', 'success');
            
            setTimeout(function() {
                window.location.href = 'index.html';
            }, 1200);
        } else {
            console.log('❌ Invalid credentials');
            showMessage('Invalid email or password', 'error');
            loginForm.classList.add('shake');
            setTimeout(function() {
                loginForm.classList.remove('shake');
            }, 500);
        }
    });
    
    function getAllUsers() {
        const registered = JSON.parse(localStorage.getItem('users') || '{}');
        return Object.assign({}, DEMO_USERS, registered);
    }
    
    function showMessage(text, type) {
        const existing = document.querySelector('.login-message');
        if (existing) existing.remove();
        
        const msg = document.createElement('div');
        msg.className = 'login-message ' + type;
        msg.innerHTML = '<i class="fas fa-' + (type === 'success' ? 'check-circle' : 'exclamation-circle') + '"></i><span>' + text + '</span>';
        
        loginForm.parentNode.insertBefore(msg, loginForm);
        
        setTimeout(function() {
            msg.remove();
        }, 5000);
    }
    
    if (localStorage.getItem('loggedIn') === 'true' || sessionStorage.getItem('loggedIn') === 'true') {
        window.location.href = 'index.html';
    }
    
    console.log('✅ Login ready!');
});
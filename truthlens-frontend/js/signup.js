console.log('📝 Signup script loaded');

window.addEventListener('load', function() {
    console.log('✅ Signup page ready');
    
    const form = document.getElementById('signupForm');
    const fullNameInput = document.getElementById('fullName');
    const emailInput = document.getElementById('email');
    const passwordInput = document.getElementById('password');
    const confirmPasswordInput = document.getElementById('confirmPassword');
    const togglePassword = document.getElementById('togglePassword');
    const toggleConfirmPassword = document.getElementById('toggleConfirmPassword');
    
    if (togglePassword) {
        togglePassword.addEventListener('click', function(e) {
            e.preventDefault();
            const type = passwordInput.type === 'password' ? 'text' : 'password';
            passwordInput.type = type;
            
            const icon = this.querySelector('i');
            icon.classList.toggle('fa-eye');
            icon.classList.toggle('fa-eye-slash');
        });
    }
    
    if (toggleConfirmPassword) {
        toggleConfirmPassword.addEventListener('click', function(e) {
            e.preventDefault();
            const type = confirmPasswordInput.type === 'password' ? 'text' : 'password';
            confirmPasswordInput.type = type;
            
            const icon = this.querySelector('i');
            icon.classList.toggle('fa-eye');
            icon.classList.toggle('fa-eye-slash');
        });
    }
    
    form.addEventListener('submit', function(e) {
        e.preventDefault();
        console.log('📝 Signup form submitted');
        
        const fullName = fullNameInput.value.trim();
        const email = emailInput.value.trim();
        const password = passwordInput.value;
        const confirmPassword = confirmPasswordInput.value;
        const agreeTerms = document.getElementById('agreeTerms').checked;
        
        if (fullName.length < 3) {
            showMessage('Name must be at least 3 characters', 'error');
            return;
        }
        
        if (!validateEmail(email)) {
            showMessage('Please enter a valid email', 'error');
            return;
        }
        
        if (password.length < 6) {
            showMessage('Password must be at least 6 characters', 'error');
            return;
        }
        
        if (password !== confirmPassword) {
            showMessage('Passwords do not match', 'error');
            return;
        }
        
        if (!agreeTerms) {
            showMessage('Please agree to Terms & Conditions', 'error');
            return;
        }
        
        const users = JSON.parse(localStorage.getItem('users') || '{}');
        
        if (users[email]) {
            showMessage('Email already registered', 'error');
            return;
        }
        
        users[email] = {
            name: fullName,
            password: password,
            created: new Date().toISOString()
        };
        
        localStorage.setItem('users', JSON.stringify(users));
        
        console.log('✅ Account created');
        showMessage('Account created successfully! Redirecting...', 'success');
        
        setTimeout(function() {
            window.location.href = 'login.html';
        }, 2000);
    });
    
    function validateEmail(email) {
        return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
    }
    
    function showMessage(text, type) {
        const existing = document.querySelector('.login-message');
        if (existing) existing.remove();
        
        const msg = document.createElement('div');
        msg.className = 'login-message ' + type;
        msg.innerHTML = '<i class="fas fa-' + (type === 'success' ? 'check-circle' : 'exclamation-circle') + '"></i><span>' + text + '</span>';
        
        form.parentNode.insertBefore(msg, form);
        
        setTimeout(function() {
            msg.remove();
        }, 5000);
    }
});
document.addEventListener('DOMContentLoaded', function() {
    const phoneInput = document.getElementById('phone');

    // Formatação do telefone enquanto digita
    phoneInput.addEventListener('input', function(e) {
        let value = e.target.value.replace(/\D/g, '');
        if (value.length <= 11) {
            value = value.replace(/(\d{2})(\d)/, '($1) $2');
            value = value.replace(/(\d{5})(\d)/, '$1-$2');
            e.target.value = value;
        }
    });

    // Feedback visual de borda ao perder o foco (opcional)
    const fields = document.querySelectorAll('#adoptionForm [required]');
    fields.forEach(field => {
        field.addEventListener('blur', function() {
            if (!field.value.trim()) {
                field.style.borderColor = '#e53e3e';
            } else {
                field.style.borderColor = '#e2e8f0';
            }
        });
    });
});

document.addEventListener('DOMContentLoaded', function() {
    const phoneInput = document.getElementById('phone');
    const form = document.getElementById('cadastroForm');

    // Formatação de telefone
    phoneInput.addEventListener('input', function(e) {
        let value = e.target.value.replace(/\D/g, '');
        if (value.length <= 11) {
            value = value.replace(/(\d{2})(\d)/, '($1) $2');
            value = value.replace(/(\d{5})(\d)/, '$1-$2');
            e.target.value = value;
        }
    });

    // Bordas vermelhas para campos obrigatórios vazios (UX)
    const requiredFields = form.querySelectorAll('[required]');
    requiredFields.forEach(field => {
        field.addEventListener('blur', function() {
            if (!field.value.trim()) {
                field.style.borderColor = '#e53e3e';
            } else {
                field.style.borderColor = '#e2e8f0';
            }
        });
    });

    // Mostrar mensagens de flash do Flask como toast
    const flashMessages = document.querySelectorAll('.flash-message');
    flashMessages.forEach(msg => {
        createToast(msg.textContent);
    });
});

// Função para criar toast
function createToast(message, duration = 4000) {
    const toast = document.createElement('div');
    toast.className = 'toast';
    toast.textContent = message;

    toast.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: #24895f;
        color: #fff;
        padding: 12px 20px;
        border-radius: 8px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        z-index: 1000;
        opacity: 0;
        transition: opacity 0.3s ease;
    `;

    document.body.appendChild(toast);

    // Aparecer
    setTimeout(() => toast.style.opacity = 1, 100);

    // Desaparecer
    setTimeout(() => {
        toast.style.opacity = 0;
        setTimeout(() => toast.remove(), 300);
    }, duration);
}

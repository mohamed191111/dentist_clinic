function toggleChat() {
    const chatContainer = document.getElementById('chatContainer');
    const chatBox = document.getElementById('chat-box');
    
    chatContainer.classList.toggle('show');
    
    if (chatContainer.classList.contains('show')) {
        chatBox.scrollTop = chatBox.scrollHeight;
    }
}

document.getElementById('chatLauncher').addEventListener('click', toggleChat);

async function sendMessage() {
    const input = document.getElementById('user-input');
    const chatBox = document.getElementById('chat-box');
    const message = input.value.trim();

    if (!message) return;

    chatBox.innerHTML += `<div class="message user-message">${message}</div>`;
    input.value = '';
    chatBox.scrollTop = chatBox.scrollHeight;

    const loadingId = 'loading-' + Date.now();
    chatBox.innerHTML += `<div id="${loadingId}" class="message ai-message">... يكتب الآن</div>`;
    chatBox.scrollTop = chatBox.scrollHeight;

    try {
        const response = await fetch('/ai-chat/', { 
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: JSON.stringify({ message: message })
        });
        
        const data = await response.json();
        
       
        document.getElementById(loadingId).remove();
        chatBox.innerHTML += `<div class="message ai-message">${data.reply}</div>`;
        chatBox.scrollTop = chatBox.scrollHeight;

    } catch (error) {
        console.error('Error:', error);
        document.getElementById(loadingId).innerHTML = "عذراً، حدث خطأ في الاتصال.";
    }
}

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

document.getElementById('user-input').addEventListener('keypress', function (e) {
    if (e.key === 'Enter') {
        sendMessage();
    }
});
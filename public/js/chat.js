// ==========================
// chat.js (AI-Powered Chatbot)
// ==========================

// DOM elements
const chatMessages = document.getElementById("chatMessages");
const userInput = document.getElementById("userInput");
const sendBtn = document.getElementById("sendBtn");
const chatList = document.getElementById("chatList");
const newChatBtn = document.getElementById("newChatBtn");

let chats = JSON.parse(localStorage.getItem("moodmate_chats")) || [];
let activeChatId = null;

// ---------- UTILITIES ----------
function saveChats() {
  localStorage.setItem("moodmate_chats", JSON.stringify(chats));
}

function createMessageElement(text, sender) {
  const div = document.createElement("div");
  div.classList.add("message", sender);
  div.textContent = text;
  return div;
}

// ---------- AI API LOGIC ----------
const API_BASE_URL = 'http://localhost:8005';

async function getAIResponse(userMsg) {
  try {
    const response = await fetch(`${API_BASE_URL}/api/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ message: userMsg })
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    return data.reply;
  } catch (error) {
    console.error('API Error:', error);
    return getFallbackResponse(userMsg);
  }
}

function getFallbackResponse(userMsg) {
  const lower = userMsg.toLowerCase();
  
  if (lower.includes("hello") || lower.includes("hi")) {
    return "👋 Hello! I'm having trouble connecting to my AI brain right now, but I'm still here to chat!";
  }
  if (lower.includes("sad") || lower.includes("depression")) {
    return "I'm sorry to hear that 😔. While my AI is offline, remember you're not alone. Consider reaching out to someone you trust.";
  }
  
  return "I'm experiencing some technical difficulties, but I'm still here to listen. How are you feeling today? 💙";
}

// ---------- MESSAGE FLOW ----------
function addMessageToChat(chatId, text, sender) {
  const chat = chats.find(c => c.id === chatId);
  if (!chat) return;

  chat.messages.push({ sender, text });
  saveChats();

  const msgEl = createMessageElement(text, sender);
  chatMessages.appendChild(msgEl);
  chatMessages.scrollTop = chatMessages.scrollHeight;
}

async function handleSend() {
  const text = userInput.value.trim();
  if (!text || !activeChatId) return;

  // Add user msg
  addMessageToChat(activeChatId, text, "user");
  userInput.value = "";

  // Show typing indicator
  const typingMsg = createMessageElement("🤔 Thinking...", "bot");
  chatMessages.appendChild(typingMsg);
  chatMessages.scrollTop = chatMessages.scrollHeight;

  try {
    // Get AI response
    const reply = await getAIResponse(text);
    
    // Remove typing indicator
    chatMessages.removeChild(typingMsg);
    
    // Add AI response
    addMessageToChat(activeChatId, reply, "bot");
  } catch (error) {
    // Remove typing indicator and show error
    chatMessages.removeChild(typingMsg);
    const errorReply = "Sorry, I'm having trouble right now. Please try again in a moment. 💙";
    addMessageToChat(activeChatId, errorReply, "bot");
  }
}

// ---------- CHAT MANAGEMENT ----------
function renderChatList() {
  chatList.innerHTML = "";
  chats.forEach(chat => {
    const item = document.createElement("div");
    item.classList.add("chat-item");
    item.textContent = chat.title;
    item.onclick = () => loadChat(chat.id);
    chatList.appendChild(item);
  });
}

function loadChat(chatId) {
  activeChatId = chatId;
  const chat = chats.find(c => c.id === chatId);

  document.getElementById("chatHeader").textContent = chat.title;
  chatMessages.innerHTML = "";

  chat.messages.forEach(msg => {
    const msgEl = createMessageElement(msg.text, msg.sender);
    chatMessages.appendChild(msgEl);
  });
  chatMessages.scrollTop = chatMessages.scrollHeight;
}

function newChat() {
  const newId = Date.now();
  const chat = {
    id: newId,
    title: "Chat " + (chats.length + 1),
    messages: []
  };
  chats.push(chat);
  saveChats();
  renderChatList();
  loadChat(newId);
}

// ---------- EVENT LISTENERS ----------
sendBtn.addEventListener("click", () => {
  handleSend();
});
userInput.addEventListener("keypress", (e) => {
  if (e.key === "Enter") {
    handleSend();
  }
});
newChatBtn.addEventListener("click", newChat);

// ---------- INIT ----------
renderChatList();
if (chats.length > 0) {
  loadChat(chats[0].id);
} else {
  newChat();
}
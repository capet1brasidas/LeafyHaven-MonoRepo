<template>
  <div v-if="!isAuthenticated" class="password-protection">
    <div class="password-container">
      <h1>LeafyHaven</h1>
      <p>Please enter password to access the website</p>
      <input
        v-model="password"
        type="password"
        placeholder="Enter password"
        @keyup.enter="checkPassword"
        ref="passwordInput"
      />
      <button @click="checkPassword">Enter Website</button>
      <div v-if="errorMessage" class="error-message">
        {{ errorMessage }}
      </div>
    </div>
  </div>
  <div v-else>
    <slot></slot>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'

const password = ref('')
const isAuthenticated = ref(false)
const errorMessage = ref('')
const passwordInput = ref<HTMLInputElement | null>(null)

const correctPassword = '666666'

const checkPassword = () => {
  if (password.value === correctPassword) {
    isAuthenticated.value = true
    errorMessage.value = ''
    // 保存认证状态到localStorage
    localStorage.setItem('greenhaven_authenticated', 'true')
  } else {
    errorMessage.value = 'Incorrect password, please try again'
    password.value = ''
    setTimeout(() => {
      passwordInput.value?.focus()
    }, 100)
  }
}

onMounted(() => {
  // 检查localStorage中是否有认证状态
  const savedAuth = localStorage.getItem('greenhaven_authenticated')
  if (savedAuth === 'true') {
    isAuthenticated.value = true
  } else {
    setTimeout(() => {
      passwordInput.value?.focus()
    }, 100)
  }
})
</script>

<style scoped>
.password-protection {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: linear-gradient(135deg, #4CAF50 0%, #45a049 100%);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 9999;
}

.password-container {
  background: white;
  padding: 2rem;
  border-radius: 10px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  text-align: center;
  min-width: 300px;
}

.password-container h1 {
  color: #4CAF50;
  margin-bottom: 1rem;
  font-size: 2rem;
}

.password-container p {
  color: #666;
  margin-bottom: 1.5rem;
}

.password-container input {
  width: 100%;
  padding: 0.8rem;
  border: 2px solid #ddd;
  border-radius: 5px;
  font-size: 1rem;
  margin-bottom: 1rem;
  box-sizing: border-box;
}

.password-container input:focus {
  outline: none;
  border-color: #4CAF50;
}

.password-container button {
  width: 100%;
  padding: 0.8rem;
  background: #4CAF50;
  color: white;
  border: none;
  border-radius: 5px;
  font-size: 1rem;
  cursor: pointer;
  transition: background 0.3s;
}

.password-container button:hover {
  background: #45a049;
}

.error-message {
  color: #f44336;
  margin-top: 1rem;
  font-size: 0.9rem;
}
</style>
import { createPinia } from 'pinia'
import { createApp } from 'vue'
import './lib/pwa'
import App from './App.vue'
import './styles/main.css'

createApp(App).use(createPinia()).mount('#app')

if ('serviceWorker' in navigator && import.meta.env.PROD) navigator.serviceWorker.register('/sw.js').catch(() => {})

import { createApp } from 'vue'
import { createPinia } from 'pinia'

import './assets/main.css'
import './assets/pages.css'
import './assets/admin.css'

import App from './App.vue'
import router from './router'
import { useAuthStore } from './stores/auth'

const pinia = createPinia()
const app = createApp(App).use(pinia)
const auth = useAuthStore(pinia)

// The router guard reads the session, so it must be restored before the router
// performs its first navigation; otherwise a valid token lands on /login.
auth
  .restore()
  .catch(() => undefined)
  .finally(() => {
    app.use(router).mount('#app')
  })
